# QA audit: dir_c894cb7_s6

- commit: `c894cb7 HEAD`, quality=low, every 6 s over 0-600 s, cams default,counter; runtime 298 s
- **FAIL**: 527 open issue groups (obj_float 3, prop_prop 38, poke:obj_float 2, poke:prop_prop 8, needle:obj_float 1, needle:rat_float 4, poke:rat_prop 56, rat_prop 175, needle:prop_prop 11, needle:rat_prop 42, rat_float 7, needle:rat_sunk 7, held_vs_surface 37, poke:rat_float 1, rat_sunk 7, held_vs_holder 32, poke:rat_sunk 7, poke:held_vs_surface 11, rat_rat 35, poke:rat_rat 14, needle:held_vs_holder 4, needle:rat_rat 7, poke:held_vs_holder 2, needle:held_vs_surface 4, needle:no_support 3, needle:rat_stacked 1, rat_stacked 2, static_prop_prop 3, rat_overlap 2, zfight_hint 1); 90 allowlisted
- **DONE gate: NOT MET**: 305 episode failures {"visible >= 10 mm":215,"prop inside furniture":51,"float/sunk >= 10 mm":39}, render 0, page errors 0, director warnings 0, pokes not reacting 0 (full list: [gate_failures.md](gate_failures.md))
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=120,300,480, 67 samples through the break (issues tagged scenario); pokes cracker_2x1@62 platerx1@61 scallion_washx1@64 porter_bx1@24 porter_ax1@67 scorerx1@69 cracker_1x4@74
- contact sheets: [default 0-576](sheet_default_01.jpg) · [counter 0-576](sheet_counter_01.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 426 (plus 264 hidden ones ≥ 1 cm, 870 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | needle:rat_float | rat:noodle_cook | kitchen | 486-540 | 60 / 60 | 84 mm | default |  / kitchen_cabinets | [crop](episodes/01_needle-rat_float_rat-noodle_cook_kitchen_t540.jpg) |
| 2 | prop_prop | kitchen | obj:spider | 210-594 | 390 / 390 | 31 mm | default,wide | kitchen_cabinets / spider_basket | [crop](episodes/02_prop_prop_kitchen_obj-spider_t594.jpg) |
| 3 | needle:rat_float | rat:chef | prop:prop_serving_plate | 126-180 | 60 / 60 | 62 mm | default,wide |  / prop_serving_plate_merged_MAT_atlas_2 | [crop](episodes/03_needle-rat_float_rat-chef_prop-prop_serving_plate_t180.jpg) |
| 4 | needle:rat_float | rat:chef | prop:prop_serving_plate | 486-540 | 60 / 60 | 62 mm | default,wide |  / prop_serving_plate_merged_MAT_atlas_2 | [crop](episodes/04_needle-rat_float_rat-chef_prop-prop_serving_plate_t540.jpg) |
| 5 | needle:rat_float | rat:chef | prop:prop_serving_plate | 306-360 | 60 / 60 | 58 mm | default,wide |  / prop_serving_plate_merged_MAT_atlas_2 | [crop](episodes/05_needle-rat_float_rat-chef_prop-prop_serving_plate_t354.jpg) |
| 6 | poke:prop_prop | kitchen | obj:spider | 61.4-80.5 | 180 / 25.1 | 31 mm | default,wide | kitchen_cabinets / spider_basket | [crop](episodes/06_poke-prop_prop_kitchen_obj-spider_t80.5.jpg) |
| 7 | prop_prop | kitchen | obj:spider | 0-96 | 96 / 102 | 31 mm | default,wide | kitchen_cabinets / spider_basket | [crop](episodes/07_prop_prop_kitchen_obj-spider_t96.jpg) |
| 8 | needle:rat_sunk | rat:cracker_1 | obj:bowl_2 | 498-540 | 42 / 48 | 41 mm | default,counter,wide |  | [crop](episodes/08_needle-rat_sunk_rat-cracker_1_obj-bowl_2_t540.jpg) |
| 9 | needle:prop_prop | kitchen | obj:spider | 300-360 | 66 / 66 | 31 mm | default,wide | kitchen_cabinets / spider_basket | [crop](episodes/09_needle-prop_prop_kitchen_obj-spider_t360.jpg) |
| 10 | needle:prop_prop | kitchen | obj:spider | 480-540 | 66 / 66 | 31 mm | default,wide | kitchen_cabinets / spider_basket | [crop](episodes/10_needle-prop_prop_kitchen_obj-spider_t540.jpg) |
| 11 | needle:rat_prop | obj:bowl_1 | rat:cracker_1 | 318-360 | 24 / 48 | 43 mm | default,wide | bowl_1 / cracker_1 (tail_01) | [crop](episodes/11_needle-rat_prop_obj-bowl_1_rat-cracker_1_t330.jpg) |
| 12 | poke:rat_rat | rat:chopper | rat:cracker_2 | 75-78 | 36 / 9 | 29 mm | default,counter,wide | chopper / cracker_2 (hips/head) | [crop](episodes/12_poke-rat_rat_rat-chopper_rat-cracker_2_t76.jpg) |
| 13 | obj_float | obj:scallions |  | 30-36 | 12 / 12 | 46 mm | wide |  | [crop](episodes/13_obj_float_obj-scallions__t36.jpg) |
| 14 | poke:prop_prop | kitchen | obj:spider | 24.4-27.5 | 24 / 9.1 | 31 mm | default,wide | kitchen_cabinets / spider_basket | [crop](episodes/14_poke-prop_prop_kitchen_obj-spider_t27.5.jpg) |
| 15 | poke:rat_rat | rat:scallion_cut | rat:scallion_wash | 61.4-65.5 | 54 / 10.1 | 19 mm | wide | scallion_cut / scallion_wash (spine_01/upper_armL) | [crop](episodes/15_poke-rat_rat_rat-scallion_cut_rat-scallion_wash_t65.jpg) |
| 16 | poke:rat_sunk | rat:peeler_1 | kitchen | 69.5-69.5 | 6 / 6 | 58 mm | default |  / kitchen_cabinets | [crop](episodes/16_poke-rat_sunk_rat-peeler_1_kitchen_t69.5.jpg) |
| 17 | poke:rat_prop | obj:ice_bath | rat:peeler_1 | 67.4-77.4 | 24 / 16 | 27 mm | default | prop_ice_bath_merged_ICE_cubes / peeler_1 (hips) | [crop](episodes/17_poke-rat_prop_obj-ice_bath_rat-peeler_1_t77.4.jpg) |
| 18 | needle:rat_sunk | rat:peeler_2 | obj:bowl_3 | 498-498 | 6 / 6 | 50 mm | default,counter,wide |  | [crop](episodes/18_needle-rat_sunk_rat-peeler_2_obj-bowl_3_t498.jpg) |
| 19 | poke:rat_prop | kitchen | rat:seasoner | 61.4-76 | 54 / 20.6 | 16 mm | counter,wide,default | kitchen_counter / seasoner (finger_1_02R) | [crop](episodes/19_poke-rat_prop_kitchen_rat-seasoner_t69.4.jpg) |
| 20 | held_vs_surface | kitchen | obj:bowl_2 | 288-288 | 6 / 6 | 48 mm | default | kitchen_counter / bowl_2 | [crop](episodes/20_held_vs_surface_kitchen_obj-bowl_2_t288.jpg) |
| 21 | poke:rat_rat | rat:cracker_1 | rat:peeler_2 | 63-65 | 36 / 8 | 20 mm | default,counter,wide | cracker_1 / peeler_2 (ear_01L/hips) | [crop](episodes/21_poke-rat_rat_rat-cracker_1_rat-peeler_2_t65.jpg) |
| 22 | rat_prop | obj:bowl_2 | rat:peeler_1 | 288-288 | 6 / 6 | 47 mm | default | bowl_2 / peeler_1 (tail_13) | [crop](episodes/22_rat_prop_obj-bowl_2_rat-peeler_1_t288.jpg) |
| 23 | poke:rat_prop | obj:salt | rat:peeler_1 | 69.4-70 | 18 / 6.6 | 27 mm | default,wide | prop_salt_merged_MAT_atlas_2 / peeler_1 (hips) | [crop](episodes/23_poke-rat_prop_obj-salt_rat-peeler_1_t70.jpg) |
| 24 | rat_prop | obj:bowl_1 | rat:chef | 522-522 | 6 / 6 | 46 mm | default | bowl_1 / chef (thighL) | [crop](episodes/24_rat_prop_obj-bowl_1_rat-chef_t522.jpg) |
| 25 | poke:rat_rat | rat:cracker_2 | rat:peeler_2 | 62-63.5 | 24 / 7.5 | 23 mm | default,counter,wide | cracker_2 / peeler_2 (upper_armL/hips) | [crop](episodes/25_poke-rat_rat_rat-cracker_2_rat-peeler_2_t63.jpg) |
| 26 | poke:rat_rat | rat:cracker_1 | rat:seasoner | 61.4-63.5 | 30 / 8.1 | 20 mm | counter,wide,default | cracker_1 / seasoner (head/spine_01) | [crop](episodes/26_poke-rat_rat_rat-cracker_1_rat-seasoner_t63.jpg) |
| 27 | rat_sunk | rat:chef | obj:egg_bowl | 390-390 | 6 / 6 | 45 mm | default |  / egg_bowl | [crop](episodes/27_rat_sunk_rat-chef_obj-egg_bowl_t390.jpg) |
| 28 | rat_prop | obj:bowl_3 | rat:scallion_cut | 486-492 | 12 / 12 | 32 mm | default,wide | bowl_3 / scallion_cut (head) | [crop](episodes/28_rat_prop_obj-bowl_3_rat-scallion_cut_t486.jpg) |
| 29 | poke:rat_rat | rat:cracker_1 | rat:cracker_2 | 65.5-72.5 | 24 / 13 | 22 mm | default,counter | cracker_1 / cracker_2 (spine_01/head) | [crop](episodes/29_poke-rat_rat_rat-cracker_1_rat-cracker_2_t67.5.jpg) |
| 30 | needle:rat_prop | obj:bowl_3 | rat:peeler_2 | 498-498 | 6 / 6 | 43 mm | default | bowl_3 / peeler_2 (shinL) | [crop](episodes/30_needle-rat_prop_obj-bowl_3_rat-peeler_2_t498.jpg) |
| 31 | needle:held_vs_holder | obj:bowl_3 | rat:porter_b | 306-312 | 12 / 12 | 29 mm | default | bowl_3 / porter_b (forearmL) | [crop](episodes/31_needle-held_vs_holder_obj-bowl_3_rat-porter_b_t312.jpg) |
| 32 | held_vs_holder | obj:bowl_1 | rat:porter_a | 264-264 | 6 / 6 | 40 mm | wide | bowl_1 / porter_a (upper_armL) | [crop](episodes/32_held_vs_holder_obj-bowl_1_rat-porter_a_t264.jpg) |
| 33 | rat_sunk | rat:porter_b | kitchen | 540-540 | 6 / 6 | 40 mm | default,wide |  / kitchen_counter | [crop](episodes/33_rat_sunk_rat-porter_b_kitchen_t540.jpg) |
| 34 | poke:rat_rat | rat:chopper | rat:scorer | 77-78 | 18 / 7 | 23 mm | default,counter,wide | chopper / scorer (spine_01/hips) | [crop](episodes/34_poke-rat_rat_rat-chopper_rat-scorer_t78.jpg) |
| 35 | poke:rat_prop | misc:letterboard | rat:chopper | 64.4-77.4 | 90 / 19 | 10 mm | default,counter,wide | ? / chopper (head) | [crop](episodes/35_poke-rat_prop_misc-letterboard_rat-chopper_t70.5.jpg) |
| 36 | poke:rat_rat | rat:peeler_2 | rat:taster | 68-77.4 | 12 / 15.4 | 27 mm | default,wide | peeler_2 / taster (hips/upper_armL) | [crop](episodes/36_poke-rat_rat_rat-peeler_2_rat-taster_t77.4.jpg) |
| 37 | needle:rat_prop | kitchen | rat:scorer | 126-180 | 60 / 60 | 12 mm | default,wide | kitchen_counter / scorer (upper_armR) | [crop](episodes/37_needle-rat_prop_kitchen_rat-scorer_t174.jpg) |
| 38 | needle:rat_rat | rat:cracker_1 | rat:porter_b | 312-330 | 18 / 24 | 22 mm | default,counter,wide | cracker_1 / porter_b (finger_4_02L/hips) | [crop](episodes/38_needle-rat_rat_rat-cracker_1_rat-porter_b_t312.jpg) |
| 39 | poke:rat_prop | kitchen | rat:noodle_cook | 61.4-80.5 | 60 / 25.1 | 12 mm | default,wide | kitchen_counter / noodle_cook (thighL) | [crop](episodes/39_poke-rat_prop_kitchen_rat-noodle_cook_t62.jpg) |
| 40 | poke:rat_sunk | rat:blancher | obj:dish_greens | 26.5-26.5 | 6 / 6 | 37 mm | wide |  | [crop](episodes/40_poke-rat_sunk_rat-blancher_obj-dish_greens_t26.5.jpg) |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| obj_float | high | obj:plate_egg |  |  | gap 67 mm | 88 | 0-300,318-330,396-594 |  |
| prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 51 | 0-258,558-594 |  |
| prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 56 | 0-276,546-594 |  |
| prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 50 | 0-276,582-594 |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_blanched_skin | depth 32 mm | 51 | 174,210,306-594 |  |
| prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 82 | 0-84,96,174,210-594 |  |
| poke:obj_float | high | obj:plate_egg |  |  | gap 51 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| poke:prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| poke:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| poke:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| needle:obj_float | high | obj:plate_egg |  |  | gap 67 mm | 33 | 120-180,300-360,480-540 |  |
| needle:rat_float | high | rat:chef | prop:prop_serving_plate |  / prop_serving_plate_merged_MAT_atlas_2 | gap 62 mm | 30 | 126-180,306-360,486-540 |  |
| poke:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| poke:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (toeR) | depth 32 mm | 24 | 25-26.5,61.4-80.5 |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 26 mm | 39 | 18,72-294 |  |
| needle:rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 250 mm | 14 | 144-174,498-540 |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (tail_01) | depth 30 mm | 25 | 6-12,24,36,48,72,84,126,150,162,180,192,… |  |
| needle:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 22 | 300-360,480-540 |  |
| needle:prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 11 | 120-180 |  |
| needle:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 11 | 120-180 |  |
| needle:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 11 | 120-180 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:cracker_1 | bowl_2 / cracker_1 (hips) | depth 50 mm | 10 | 324-330,498-540 |  |
| needle:rat_float | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | gap 84 mm | 10 | 486-540 |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_cabinets / scorer (thighL) | depth 31 mm | 15 | 60,84-96,108,150,228,354-360,402,426-432… |  |
| needle:rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (tail_01) | depth 43 mm | 9 | 300,318-360 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (thighL) | depth 50 mm | 8 | 318-360 |  |
| rat_float | high | rat:porter_b | kitchen |  / fridge_door_l | gap 247 mm | 7 | 6-18,360,516-528 |  |
| needle:rat_sunk | high | rat:cracker_1 | obj:bowl_2 |  | depth 41 mm | 7 | 498-522,534-540 |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 5 | 0-12,30-36 |  |
| needle:rat_sunk | high | rat:porter_b | obj:bowl_2 |  | depth 55 mm | 4 | 318,336,348-354 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 34 mm | 3 | 102,120-126 |  |
| needle:rat_sunk | high | rat:noodle_cook | prop:prop_cookbooks |  / prop_cookbooks_merged_MAT_atlas_2 | depth 59 mm | 3 | 126-132,180 |  |
| poke:rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 50 mm | 3 | 67.4-68 |  |
| poke:rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (tail_02) | depth 31 mm | 10 | 63-68 |  |
| rat_float | high | rat:porter_a | kitchen |  / fridge_door_l | gap 247 mm | 2 | 12,288 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_1 | bowl_2 / peeler_1 (tail_13) | depth 47 mm | 2 | 288,528 |  |
| needle:rat_sunk | high | rat:chopper | kitchen |  / kitchen_cabinets | depth 55 mm | 2 | 126-132 |  |
| needle:rat_sunk | high | rat:chopper | obj:tomato_1 |  / tom_whole_skin | depth 51 mm | 2 | 306-312 |  |
| needle:rat_prop | high | obj:bowl_3 | rat:peeler_2 | bowl_3 / peeler_2 (shinL) | depth 43 mm | 2 | 318,498 |  |
| needle:rat_prop | high | kitchen | rat:chopper | kitchen_cabinets / chopper (tail_01) | depth 32 mm | 5 | 126-132,336-342,354 |  |
| rat_sunk | high | rat:scorer | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 6 |  |
| held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 39 mm | 1 | 30 |  |
| rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 370 mm | 1 | 36 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (upper_armL) | depth 40 mm | 1 | 264 |  |
| held_vs_surface | high | kitchen | obj:bowl_2 | kitchen_counter / bowl_2 | depth 48 mm | 1 | 288 |  |
| rat_sunk | high | rat:scorer | obj:compost |  / compost_bowl | depth 36 mm | 1 | 294 |  |
| rat_sunk | high | rat:chef | obj:egg_bowl |  / egg_bowl | depth 45 mm | 1 | 390 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (tail_01) | depth 37 mm | 1 | 408 |  |
| rat_prop | high | obj:bowl_1 | rat:chef | bowl_1 / chef (thighL) | depth 46 mm | 1 | 522 |  |
| held_vs_surface | high | obj:bowl_1 | obj:bowl_3 | bowl_1 / bowl_3 | depth 47 mm | 1 | 528 |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_counter | depth 40 mm | 1 | 540 |  |
| poke:rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 49 mm | 1 | 64.4 |  |
| poke:rat_sunk | high | rat:blancher | obj:dish_greens |  | depth 37 mm | 1 | 26.5 |  |
| poke:held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 43 mm | 1 | 27.5 |  |
| poke:rat_sunk | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | depth 58 mm | 1 | 69.5 |  |
| poke:rat_sunk | high | rat:peeler_1 | obj:salt |  / prop_salt_merged_MAT_atlas_2 | depth 38 mm | 1 | 69.4 |  |
| needle:rat_sunk | high | rat:peeler_2 | obj:bowl_3 |  | depth 50 mm | 1 | 498 |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 33 mm | 2 | 132,174 |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (forearmR) | depth 28 mm | 13 | 18-24,144,174,222,240,324-330,390,414,48… |  |
| held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 32 mm | 1 | 30 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (head) | depth 32 mm | 3 | 486-492,564 |  |
| needle:rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 31 mm | 3 | 306-312,360 |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 22 mm | 31 | 306-372,384-462,474-486,498-504 |  |
| prop_prop | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 1 | 96 |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (hips/head) | depth 30 mm | 6 | 6-12,348,570,582-588 |  |
| rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 31 mm | 2 | 84,204 |  |
| poke:rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (hips/head) | depth 29 mm | 6 | 75-78 |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_cabinets / peeler_1 (forearmL) | depth 26 mm | 16 | 18,66,132,156,168-174,186,210-216,246-25… |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_02) | depth 26 mm | 15 | 69.5-80.5 |  |
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (forearmL) | depth 14 mm | 65 | 0,72-96,120-126,138,162,180,198-204,216-… |  |
| poke:obj_float | high | obj:tomato_1 |  |  | gap 28 mm | 8 | 75.4-80.5 |  |
| prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 100 | 0-594 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (ear_01R) | depth 29 mm | 2 | 372,546 |  |
| rat_float | high | rat:plater | kitchen |  / kitchen_counter | gap 29 mm | 1 | 408 |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (thighR) | depth 17 mm | 36 | 12,48-78,96-114,126,144,162,180,216,228-… |  |
| needle:held_vs_holder | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (forearmL) | depth 29 mm | 2 | 306-312 |  |
| needle:rat_prop | high | obj:spider | rat:plater | spider_basket / plater (upper_armR) | depth 26 mm | 10 | 126-180 |  |
| obj_float | high | obj:tomato_1 |  |  | gap 28 mm | 3 | 78-90 |  |
| poke:rat_sunk | high | rat:noodle_cook | prop:stand_porters_group |  / stand_porter_b_merged_MAT_atlas_2 | depth 28 mm | 1 | 24.4 |  |
| rat_prop | high | obj:tomato_2 | rat:cracker_2 | tom_scored_skin / cracker_2 (hips) | depth 28 mm | 1 | 84 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (ear_01R) | depth 27 mm | 2 | 426-432 |  |
| poke:rat_rat | high | rat:peeler_2 | rat:taster | peeler_2 / taster (hips/upper_armL) | depth 27 mm | 2 | 68,77.4 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_1 | bowl_3 / peeler_1 (tail_13) | depth 28 mm | 1 | 288 |  |
| poke:rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_ICE_cubes / peeler_1 (hips) | depth 27 mm | 4 | 67.4-68,77.4 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (spine_02/spine_01) | depth 27 mm | 3 | 36,78,258 |  |
| poke:rat_prop | high | obj:salt | rat:peeler_1 | prop_salt_merged_MAT_atlas_2 / peeler_1 (hips) | depth 27 mm | 3 | 69.4-70 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (hips/head) | depth 27 mm | 3 | 306-312,366 |  |
| rat_prop | high | obj:bowl_2 | rat:taster | bowl_2 / taster (head) | depth 27 mm | 1 | 516 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (tail_03) | depth 27 mm | 1 | 354 |  |
| rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (upper_armL) | depth 21 mm | 19 | 18-24,36,48,78,132,174-180,222,300-306,3… |  |
| rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (spine_01) | depth 26 mm | 2 | 66,210 |  |
| needle:rat_prop | high | obj:plate_egg | rat:chopper | plate_egg / chopper (hips) | depth 25 mm | 7 | 498-534 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (tail_01) | depth 17 mm | 29 | 30-60,72-78,90-120,132-138,162-168,180-2… |  |
| rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (hips) | depth 26 mm | 1 | 48 |  |
| rat_rat | high | rat:cracker_2 | rat:scallion_wash | cracker_2 / scallion_wash (hips/thighR) | depth 26 mm | 1 | 528 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (head/hips) | depth 25 mm | 3 | 36,48,120 |  |
| prop_prop | high | kitchen | obj:bowl_3 | kitchen_counter / bowl_3 | depth 26 mm | 1 | 288 |  |
| poke:held_vs_surface | high | kitchen | obj:egg_2 | kitchen_counter / egg_whole | depth 23 mm | 10 | 61.4-65.5 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (upper_armR) | depth 26 mm | 1 | 264 |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 25 mm | 3 | 456,468,480 |  |
| poke:rat_prop | high | obj:dish_greens | rat:blancher | dish_greens / blancher (thighR) | depth 25 mm | 1 | 26.5 |  |
| held_vs_surface | high | kitchen | obj:ladle | kitchen_counter / dyn_ladle_merged_MAT_atlas_2 | depth 25 mm | 1 | 498 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (forearmL) | depth 23 mm | 7 | 69.4-70.5,77-78 |  |
| needle:rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (hips) | depth 22 mm | 10 | 138,156-180,300-312,342 |  |
| needle:rat_prop | high | obj:tomato_1 | rat:plater | tom_blanched_skin / plater (upper_armR) | depth 24 mm | 4 | 126,138-150 |  |
| prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 9 mm | 51 | 0-258,558-594 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 2 | 174-180 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 2 | 216-222 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 16 mm | 26 | 26.5-27.5,61.4-80.5 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (ear_01L) | depth 24 mm | 3 | 144,156,186 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 2 | 138-144 |  |
| poke:rat_rat | high | rat:peeler_1 | rat:seasoner | peeler_1 / seasoner (tail_01/hips) | depth 24 mm | 2 | 62.4-63 |  |
| poke:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_wash | dish_whites / scallion_wash (thighR) | depth 24 mm | 1 | 66.5 |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (upper_armL) | depth 17 mm | 22 | 12-24,36,60,156,192,216-222,276,300,336,… |  |
| rat_prop | high | obj:dish_greens | rat:peeler_2 | dish_greens / peeler_2 (shoulderR) | depth 24 mm | 1 | 456 |  |
| needle:held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 24 mm | 1 | 480 |  |
| rat_rat | high | rat:chef | rat:chopper | chef / chopper (head/hips) | depth 24 mm | 3 | 408-414,498 |  |
| rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (hips) | depth 24 mm | 2 | 6,30 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 1 | 6 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (hips/head) | depth 22 mm | 7 | 306-312,324,390-396,408-414 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 1 | 6 |  |
| needle:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 33 | 120-180,300-360,480-540 |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (upper_armL) | depth 20 mm | 14 | 12,54,138-144,168,276-288,306,378,468,49… |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 1 | 168 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 1 | 204 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 1 | 246 |  |
| poke:rat_rat | high | rat:cracker_2 | rat:peeler_2 | cracker_2 / peeler_2 (upper_armL/hips) | depth 23 mm | 4 | 62-63.5 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (forearmL) | depth 23 mm | 3 | 54,78,300 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 100 | 0-594 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 2 | 150-156 |  |
| needle:rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (spine_01/spine_02) | depth 21 mm | 10 | 306-360 |  |
| poke:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (finger_1_02R) | depth 20 mm | 12 | 24.4-27.5,67.4-70,77-80.5 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (upper_armL) | depth 22 mm | 8 | 318-324,336-342,378,390-402 |  |
| rat_prop | high | obj:dish_whites | rat:cracker_1 | dish_whites / cracker_1 (footL) | depth 24 mm | 1 | 366 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (upper_armR) | depth 23 mm | 4 | 61.4-63 |  |
| rat_prop | high | obj:tomato_3 | rat:scorer | tom_peeled_flesh / scorer (ear_01L) | depth 23 mm | 2 | 264,276 |  |
| prop_prop | high | obj:dish_greens | prop:prop_mug | dish_greens / prop_mug_merged_MAT_atlas_2 | depth 23 mm | 2 | 486-492 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_1 | cracker_1 / peeler_1 (thighR/hips) | depth 24 mm | 1 | 552 |  |
| needle:rat_prop | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (spine_02) | depth 23 mm | 2 | 300,312 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 23 mm | 1 | 0 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (spine_01/head) | depth 22 mm | 5 | 65.5-72.5 |  |
| held_vs_surface | high | obj:spider | obj:tomato_2 | spider_basket / tom_scored_skin | depth 23 mm | 1 | 132 |  |
| needle:rat_prop | high | obj:bowl_1 | rat:scorer | bowl_1 / scorer (hips) | depth 22 mm | 4 | 498-510,540 |  |
| poke:rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (spine_01/hips) | depth 23 mm | 3 | 77-78 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 23 mm | 1 | 186 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:scorer | tom_scored_skin / scorer (forearmL) | depth 22 mm | 3 | 77-78 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (ear_01L) | depth 22 mm | 2 | 300,552 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 8 mm | 46 | 324-594 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 13 mm | 30 | 0-6,18,42,66,84-96,126-132,198-210,246-2… |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 3 | 0,288-294 |  |
| needle:rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (finger_4_02L/hips) | depth 22 mm | 3 | 312,324-330 |  |
| rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (ear_01L) | depth 22 mm | 2 | 126,138 |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (spine_02/head) | depth 22 mm | 1 | 402 |  |
| poke:rat_prop | high | obj:dish_whites | rat:blancher | dish_whites / blancher (head) | depth 22 mm | 1 | 26.5 |  |
| held_vs_surface | high | kitchen | obj:egg_1 | kitchen_counter / egg_whole | depth 22 mm | 1 | 36 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (spine_02) | depth 21 mm | 4 | 306-312,366,402 |  |
| poke:rat_rat | high | rat:scallion_cut | rat:scallion_wash | scallion_cut / scallion_wash (spine_01/upper_armL) | depth 19 mm | 9 | 61.4-65.5 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (head/spine_01) | depth 20 mm | 5 | 61.4-63.5 |  |
| held_vs_surface | high | kitchen | obj:egg_4 | kitchen_counter / egg_whole | depth 22 mm | 1 | 114 |  |
| rat_prop | high | obj:tomato_3 | rat:chopper | tom_peeled_flesh / chopper (hips) | depth 22 mm | 1 | 270 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_whole_skin / tom_whole_skin | depth 22 mm | 1 | 0 |  |
| rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (thighR) | depth 21 mm | 4 | 480,516-528 |  |
| held_vs_surface | high | kitchen | obj:egg_3 | kitchen_counter / egg_whole | depth 22 mm | 1 | 90 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (ear_01L/spine_02) | depth 20 mm | 4 | 312,324-330,516 |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_counter / blancher (finger_4_02R) | depth 14 mm | 23 | 62-80.5 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (tail_14) | depth 20 mm | 6 | 138-150,480-492 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:peeler_2 | cracker_1 / peeler_2 (ear_01L/hips) | depth 20 mm | 6 | 63-65 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (head/spine_02) | depth 21 mm | 2 | 450,516 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (ear_01L) | depth 20 mm | 2 | 12,30 |  |
| rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (handR) | depth 12 mm | 27 | 0,18,72,216,234-252,270-282,300-306,330,… |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (head/spine_02) | depth 20 mm | 2 | 60,114 |  |
| rat_prop | high | obj:colander | rat:porter_a | colander_body / porter_a (thighR) | depth 20 mm | 1 | 450 |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (finger_1_02R) | depth 16 mm | 13 | 24.4-27.5,61.4-76 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (hips) | depth 20 mm | 3 | 324,390,408 |  |
| needle:rat_rat | high | rat:cracker_2 | rat:porter_a | cracker_2 / porter_a (head/head) | depth 20 mm | 3 | 144-150,162 |  |
| held_vs_holder | high | obj:colander | rat:plater | colander_body / plater (head) | depth 20 mm | 2 | 408,450 |  |
| poke:rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (chest/ear_01L) | depth 20 mm | 2 | 27.5,80.5 |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 1 | 30 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 1 | 108 |  |
| poke:held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 1 | 80.5 |  |
| needle:rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (hips) | depth 20 mm | 1 | 480 |  |
| rat_prop | high | obj:tomato_2 | rat:blancher | tom_scored_skin / blancher (thighR) | depth 20 mm | 1 | 96 |  |
| poke:rat_prop | high | kitchen | rat:peeler_1 | kitchen_cabinets / peeler_1 (head) | depth 14 mm | 20 | 61.4-80.5 |  |
| rat_prop | high | obj:spider | rat:scorer | spider_basket / scorer (spine_02) | depth 20 mm | 1 | 96 |  |
| rat_prop | high | prop:prop_jars | rat:porter_b | prop_jars_merged_FOOD_atlas / porter_b (head) | depth 19 mm | 2 | 384,510 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (forearmL) | depth 20 mm | 1 | 462 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (forearmR) | depth 19 mm | 4 | 6-12,264,276 |  |
| poke:rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (head/spine_02) | depth 20 mm | 1 | 27.5 |  |
| poke:prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 9 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| needle:rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (tail_01) | depth 19 mm | 3 | 300-312 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (hips) | depth 18 mm | 5 | 6,18,264-270,300 |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (forearmR) | depth 19 mm | 2 | 360-366 |  |
| poke:rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 18 mm | 5 | 66.5-72.5 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (hips) | depth 19 mm | 1 | 18 |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (hips) | depth 16 mm | 10 | 18,72,120,144,174,354,450,486,534,576 |  |
| rat_prop | high | obj:plating_spider | rat:porter_a | spider_basket / porter_a (hips) | depth 19 mm | 1 | 366 |  |
| rat_rat | high | rat:scallion_cut | rat:scallion_wash | scallion_cut / scallion_wash (spine_01/ear_01L) | depth 19 mm | 2 | 54-60 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (forearmR) | depth 19 mm | 1 | 66 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (thighL) | depth 19 mm | 1 | 61.4 |  |
| needle:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (forearmL) | depth 19 mm | 1 | 300 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (forearmL) | depth 18 mm | 3 | 168,252,540 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (spine_02) | depth 19 mm | 2 | 336-342 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (head) | depth 17 mm | 7 | 306-324,336-342,366 |  |
| poke:rat_sunk | high | rat:peeler_2 | obj:tasting_spoon |  | depth 19 mm | 1 | 77.4 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (spine_02) | depth 17 mm | 7 | 300-312,348,366,396,408 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (hips) | depth 19 mm | 1 | 282 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 18 mm | 2 | 6,168 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_board | tom_whole_skin / prop_board_merged_MAT_atlas_2 | depth 19 mm | 1 | 6 |  |
| held_vs_surface | high | obj:spider | obj:tomato_3 | dyn_spider_merged_MAT_atlas_2 / tom_scored_skin | depth 19 mm | 1 | 132 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:scorer | bowl_2 / scorer (ear_01R) | depth 19 mm | 1 | 522 |  |
| poke:held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged_MAT_atlas_2 / prop_board_merged_MAT_atlas_2 | depth 18 mm | 3 | 24.4-26.5 |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (forearmL) | depth 15 mm | 11 | 12,144,168,180-186,216,246,264,342,546,5… |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | depth 17 mm | 5 | 18,324-342 |  |
| prop_prop | high | kitchen | obj:noodle_clump_3 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 18 mm | 1 | 432 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 33 | 120-180,300-360,480-540 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (thighL) | depth 18 mm | 2 | 198,234 |  |
| needle:rat_prop | high | prop:prop_cookbooks | rat:noodle_cook | prop_cookbooks_merged_MAT_atlas_2 / noodle_cook (tail_01) | depth 12 mm | 20 | 126-180,306-360 |  |
| rat_rat | high | rat:chopper | rat:scallion_cut | chopper / scallion_cut (thighR/thighR) | depth 18 mm | 1 | 534 |  |
| needle:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_03) | depth 18 mm | 1 | 120 |  |
| poke:held_vs_surface | high | obj:egg_3 | obj:egg_4 | egg_whole / egg_whole | depth 18 mm | 1 | 80.5 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (forearmL) | depth 16 mm | 8 | 72,168,234,282,366,408,468,492 |  |
| held_vs_surface | high | kitchen | obj:wok_spoon | kitchen_counter / spoon | depth 18 mm | 1 | 408 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (spine_02) | depth 18 mm | 2 | 150,162 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 1 | 0 |  |
| rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (shoulderR) | depth 18 mm | 1 | 48 |  |
| rat_rat | high | rat:chopper | rat:taster | chopper / taster (spine_01/shinR) | depth 18 mm | 1 | 90 |  |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (spine_01) | depth 17 mm | 3 | 276,294,558 |  |
| needle:rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (finger_3_02L/head) | depth 17 mm | 2 | 318,498 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged_MAT_atlas_2 / porter_a (spine_02) | depth 18 mm | 1 | 360 |  |
| rat_prop | high | obj:egg_bowl | rat:plater | egg_bowl / plater (chest) | depth 18 mm | 1 | 504 |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 39 | 0-24,390,402-594 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (head) | depth 18 mm | 1 | 18 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_18 / plater (head) | depth 18 mm | 1 | 408 |  |
| rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (upper_armR/hips) | depth 17 mm | 3 | 228,246,522 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (ear_01R) | depth 18 mm | 1 | 18 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01L) | depth 17 mm | 2 | 108,138 |  |
| rat_prop | high | prop:prop_mug | rat:peeler_2 | prop_mug_merged_MAT_atlas_2 / peeler_2 (spine_01) | depth 17 mm | 1 | 60 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_b_merged_MAT_atlas_2 / noodle_cook (forearmR) | depth 17 mm | 1 | 24.4 |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (upper_armR/head) | depth 17 mm | 1 | 552 |  |
| rat_rat | high | rat:peeler_1 | rat:plater | peeler_1 / plater (spine_01/head) | depth 17 mm | 1 | 438 |  |
| held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_scored_skin | depth 17 mm | 1 | 96 |  |
| rat_rat | high | rat:chef | rat:porter_a | chef / porter_a (tail_03/thighR) | depth 17 mm | 1 | 516 |  |
| poke:rat_sunk | high | rat:noodle_cook | obj:long_chopsticks |  / dyn_chopsticks_b | depth 17 mm | 1 | 69.4 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:noodle_cook | prop_fruit_bowl_merged_FOOD_atlas_16 / noodle_cook (tail_01) | depth 17 mm | 1 | 36 |  |
| needle:rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (spine_02) | depth 17 mm | 1 | 306 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 16 mm | 3 | 0-12 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (shinL) | depth 16 mm | 3 | 396-408 |  |
| rat_prop | high | obj:egg_bowl | rat:scallion_cut | egg_bowl / scallion_cut (shoulderL) | depth 17 mm | 1 | 348 |  |
| poke:held_vs_surface | high | obj:carton | obj:egg_3 | carton / egg_whole | depth 17 mm | 1 | 80.5 |  |
| poke:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (spine_02) | depth 13 mm | 13 | 69.4-79.5 |  |
| held_vs_surface | high | obj:pot | prop:prop_fruit_bowl | prop_pot_merged_MAT_atlas_2 / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 17 mm | 1 | 36 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_3 | recipe_card / tom_blanched_skin | depth 16 mm | 2 | 108,216 |  |
| rat_prop | high | obj:colander | rat:cracker_1 | colander_body / cracker_1 (hips) | depth 15 mm | 5 | 420-444 |  |
| poke:rat_prop | high | obj:brush | rat:scorer | brush / scorer (thighR) | depth 16 mm | 2 | 26.5-27.5 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (thighL) | depth 14 mm | 7 | 300,414,432-438,462,492,504 |  |
| needle:rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (finger_1_02L) | depth 16 mm | 1 | 492 |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (spine_01) | depth 15 mm | 4 | 306-312,366,486 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 22 | 72,84-102,114-126,138,150-156,168-210,24… |  |
| rat_prop | high | obj:dish_whites | rat:plater | dish_whites / plater (head) | depth 16 mm | 1 | 504 |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_02) | depth 16 mm | 2 | 312,390 |  |
| poke:rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (head) | depth 12 mm | 14 | 69.4-80.5 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (neck) | depth 16 mm | 1 | 18 |  |
| rat_prop | high | prop:prop_dish_rack | rat:porter_b | prop_dish_rack_merged_MAT_atlas_2 / porter_b (thighL) | depth 16 mm | 1 | 258 |  |
| poke:rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (spine_02/finger_2_02L) | depth 16 mm | 1 | 68 |  |
| rat_float | high | rat:peeler_1 | kitchen |  / kitchen_counter | gap 16 mm | 1 | 60 |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (handL) | depth 15 mm | 5 | 36,306,336,354,570 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 16 mm | 1 | 120 |  |
| needle:rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 16 mm | 1 | 120 |  |
| rat_prop | high | prop:stand_chef | rat:blancher | stand_chef_merged_MAT_atlas_2 / blancher (head) | depth 16 mm | 1 | 12 |  |
| rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (ear_01R/head) | depth 16 mm | 1 | 36 |  |
| rat_prop | high | obj:wok | rat:blancher | prop_wok_merged_MAT_atlas_2 / blancher (hips) | depth 16 mm | 1 | 60 |  |
| held_vs_surface | high | obj:knife | obj:tomato_1 | dyn_knife_merged_MAT_atlas_2 / tom_halved_1_1 | depth 16 mm | 1 | 288 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (thighR) | depth 15 mm | 2 | 42,570 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 13 mm | 8 | 420-426,456-462,486-504 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 15 mm | 1 | 96 |  |
| rat_prop | high | prop:prop_oil | rat:scorer | prop_oil_merged_MAT_atlas_2 / scorer (spine_01) | depth 15 mm | 1 | 114 |  |
| poke:rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (finger_4_02R) | depth 15 mm | 3 | 72.5-76 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_board | tom_quartered_1_1 / prop_board_merged_MAT_atlas_2 | depth 15 mm | 1 | 276 |  |
| rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (head) | depth 15 mm | 1 | 426 |  |
| rat_rat | high | rat:peeler_2 | rat:scallion_cut | peeler_2 / scallion_cut (spine_01/head) | depth 15 mm | 1 | 456 |  |
| needle:rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (upper_armR) | depth 12 mm | 10 | 126-180 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (spine_02) | depth 15 mm | 2 | 84,96 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (neck) | depth 15 mm | 1 | 324 |  |
| poke:rat_prop | high | kitchen | rat:peeler_2 | kitchen_cabinets / peeler_2 (shinR) | depth 13 mm | 7 | 71.5-77 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_b | prop_garlic_merged_FOOD_atlas_6 / porter_b (thighL) | depth 15 mm | 1 | 270 |  |
| prop_prop | high | kitchen | obj:noodle_clump_1 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 15 mm | 1 | 414 |  |
| rat_sunk | high | rat:scallion_wash | prop:prop_dish_rack |  / prop_dish_rack_merged_MAT_atlas_2 | depth 15 mm | 1 | 552 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 15 | 64.4-77.4 |  |
| rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (thighL) | depth 14 mm | 2 | 138,510 |  |
| poke:held_vs_surface | high | obj:tomato_1 | prop:stand_reader | tom_scored_skin / stand_reader_merged_MAT_atlas_2 | depth 14 mm | 4 | 63.5-65 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (upper_armL) | depth 11 mm | 12 | 72,156,186,402-408,420-426,462,486,504,5… |  |
| rat_prop | high | prop:prop_dish_rack | rat:noodle_cook | prop_dish_rack_merged_MAT_atlas_2 / noodle_cook (spine_01) | depth 14 mm | 1 | 6 |  |
| held_vs_surface | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 14 mm | 1 | 552 |  |
| rat_rat | high | rat:noodle_cook | rat:plater | noodle_cook / plater (ear_01R/head) | depth 14 mm | 1 | 0 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (head/forearmL) | depth 14 mm | 1 | 312 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 14 mm | 1 | 348 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:seasoner | tom_scored_skin / seasoner (ear_01L) | depth 14 mm | 2 | 62-62.4 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_scored_calyx / scorer (spine_01) | depth 14 mm | 1 | 96 |  |
| needle:rat_rat | high | rat:scorer | rat:taster | scorer / taster (head/head) | depth 14 mm | 1 | 510 |  |
| held_vs_surface | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_quartered_0_2 | depth 14 mm | 1 | 282 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (tail_01) | depth 13 mm | 5 | 312,360-372,384 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (thighR) | depth 14 mm | 1 | 288 |  |
| poke:rat_prop | high | obj:egg_2 | rat:blancher | egg_whole / blancher (head) | depth 14 mm | 1 | 24.4 |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (handR) | depth 12 mm | 7 | 144,216-222,252,552-558,588 |  |
| rat_prop | high | prop:stand_porters_group | rat:peeler_1 | stand_porter_a_merged_MAT_atlas_2 / peeler_1 (shoulderR) | depth 13 mm | 2 | 540-546 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 14 mm | 1 | 366 |  |
| rat_prop | high | prop:prop_garlic | rat:noodle_cook | prop_garlic_merged_FOOD_atlas_6 / noodle_cook (finger_4_02R) | depth 14 mm | 1 | 516 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (hips/thighR) | depth 12 mm | 5 | 558,570-582,594 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 14 mm | 1 | 264 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (footR) | depth 14 mm | 1 | 390 |  |
| rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (tail_01/thighR) | depth 13 mm | 1 | 78 |  |
| rat_rat | high | rat:porter_a | rat:scallion_wash | porter_a / scallion_wash (spine_02/finger_3_02R) | depth 13 mm | 3 | 414,432,498 |  |
| rat_prop | high | obj:carton | rat:blancher | carton / blancher (thighR) | depth 13 mm | 1 | 48 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (head) | depth 13 mm | 1 | 558 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (spine_01) | depth 13 mm | 3 | 276,540,552 |  |
| needle:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (ear_01R) | depth 12 mm | 3 | 120,300,480 |  |
| rat_prop | high | obj:bowl_3 | rat:blancher | bowl_3 / blancher (head) | depth 13 mm | 1 | 564 |  |
| held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged_MAT_atlas_2 / prop_board_merged_MAT_atlas_2 | depth 13 mm | 1 | 24 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (shinR) | depth 13 mm | 1 | 54 |  |
| rat_prop | high | obj:oil_dish | rat:plater | oil_dish / plater (toeR) | depth 13 mm | 1 | 504 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 2 | 540-546 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 13 mm | 1 | 42 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (forearmL) | depth 9 mm | 11 | 24.4,64.4-79.5 |  |
| rat_float | high | rat:scallion_cut | kitchen |  / kitchen_counter | gap 12 mm | 2 | 300,456 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeling_skin / peeler_2 (shinL) | depth 13 mm | 1 | 156 |  |
| rat_rat | high | rat:chopper | rat:peeler_2 | chopper / peeler_2 (thighL/tail_01) | depth 12 mm | 1 | 264 |  |
| poke:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (finger_3_02R) | depth 11 mm | 4 | 69.4-76.4 |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged_MAT_atlas_2 / porter_a (footR) | depth 12 mm | 2 | 378,558 |  |
| needle:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (handR) | depth 10 mm | 7 | 126-132,300-312,486-492 |  |
| needle:rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (tail_14) | depth 12 mm | 1 | 150 |  |
| poke:held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (neck) | depth 12 mm | 3 | 24.4-26.5 |  |
| needle:rat_float | high | rat:scallion_cut | kitchen |  / kitchen_counter | gap 12 mm | 1 | 300 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 20 | 0,24-30,48,60-66,78-84,126,180-186,204-2… |  |
| poke:rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (finger_4_02R) | depth 10 mm | 7 | 24.4-25,67.4-70.5 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 9 mm | 9 | 65.5-66.5,74.4-80.5 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:chopper | tasting_spoon / chopper (upper_armR) | depth 12 mm | 2 | 510,522 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (hips/thighL) | depth 12 mm | 1 | 390 |  |
| needle:prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 9 mm | 11 | 120-180 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:blancher | prop_scallion_dishes_merged_MAT_atlas_2 / blancher (thighR) | depth 12 mm | 1 | 36 |  |
| rat_prop | high | obj:plate_egg | rat:plater | plate_egg / plater (spine_01) | depth 12 mm | 1 | 504 |  |
| rat_prop | high | obj:pot | rat:scallion_wash | prop_pot_merged_MAT_atlas_2 / scallion_wash (head) | depth 12 mm | 1 | 552 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footL) | depth 6 mm | 17 | 12,186,234-240,258,282,306,330-336,354-3… |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_b_merged_MAT_atlas_2 / porter_b (forearmL) | depth 8 mm | 11 | 66,414-432,456-462,480-498 |  |
| rat_sunk | high | rat:scorer | obj:spider |  / spider_basket | depth 12 mm | 1 | 96 |  |
| needle:rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (spine_02/tail_07) | depth 11 mm | 2 | 126-132 |  |
| rat_prop | high | obj:dish_greens | rat:porter_b | dish_greens / porter_b (thighL) | depth 12 mm | 1 | 264 |  |
| needle:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (head/ear_01L) | depth 12 mm | 1 | 120 |  |
| rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_01) | depth 11 mm | 1 | 54 |  |
| poke:held_vs_surface | high | obj:recipe_card | obj:tomato_1 | recipe_card / tom_scored_skin | depth 11 mm | 1 | 65 |  |
| needle:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (tail_14) | depth 10 mm | 5 | 336-360 |  |
| rat_prop | high | obj:bowl_3 | rat:cracker_1 | bowl_3 / cracker_1 (ear_01L) | depth 11 mm | 1 | 282 |  |
| poke:rat_prop | high | obj:egg_2 | rat:cracker_1 | egg_cracked / cracker_1 (head) | depth 11 mm | 1 | 72.5 |  |
| poke:rat_rat | high | rat:cracker_2 | rat:scorer | cracker_2 / scorer (hips/upper_armL) | depth 11 mm | 1 | 77.4 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | beaten_foam / cracker_1 (head) | depth 11 mm | 2 | 306-312 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 5 | 36,54-72 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 1 | 270 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 11 mm | 1 | 24 |  |
| poke:rat_prop | high | obj:spider | rat:peeler_1 | spider_basket / peeler_1 (footR) | depth 10 mm | 3 | 74.4-75.4 |  |
| needle:prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 8 mm | 11 | 480-540 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 11 mm | 1 | 234 |  |
| rat_prop | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (thighR) | depth 11 mm | 1 | 270 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_peeling_skin / peeler_2 (upper_armL) | depth 11 mm | 1 | 192 |  |
| poke:rat_prop | high | obj:carton | rat:blancher | carton / blancher (upper_armR) | depth 11 mm | 1 | 24.4 |  |
| rat_prop | high | obj:noodles | rat:cracker_1 | dyn_noodles_cooked_merged_FOOD_atlas_18 / cracker_1 (tail_01) | depth 10 mm | 4 | 420-438 |  |
| needle:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (spine_01) | depth 9 mm | 7 | 300,324-354 |  |
| needle:held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 7 mm | 10 | 126-180 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_14) | depth 10 mm | 2 | 36,294 |  |
| prop_prop | high | obj:egg_1 | obj:ladle | egg_whole / dyn_ladle_merged_MAT_atlas_2 | depth 10 mm | 1 | 18 |  |
| poke:rat_prop | high | prop:prop_oil | rat:peeler_1 | prop_oil_merged_MAT_atlas_2 / peeler_1 (thighR) | depth 10 mm | 1 | 70.5 |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_counter / dyn_spider_merged_MAT_atlas_2 | depth 9 mm | 5 | 324-342,438 |  |
| rat_prop | high | prop:prop_mug | rat:blancher | prop_mug_merged_MAT_atlas_2 / blancher (spine_02) | depth 10 mm | 1 | 564 |  |
| needle:rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (tail_01) | depth 7 mm | 11 | 300-318,342,360,486-498,522,540 |  |
| poke:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (head) | depth 9 mm | 5 | 24.4-26.5,67.4-69.5 |  |
| rat_prop | high | obj:wok | rat:noodle_cook | prop_wok_merged_MAT_atlas_2 / noodle_cook (head) | depth 10 mm | 1 | 510 |  |
| poke:rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (thighR/ear_01R) | depth 10 mm | 1 | 24.4 |  |
| rat_prop | high | prop:stand_porters_group | rat:plater | stand_porter_a_merged_MAT_atlas_2 / plater (thighR) | depth 10 mm | 1 | 450 |  |
| needle:held_vs_surface | high | obj:bowl_2 | obj:dish_greens | bowl_2 / dish_greens | depth 6 mm | 11 | 480-540 |  |
| held_vs_surface | high | obj:carton | obj:ladle | carton / dyn_ladle_merged_MAT_atlas_2 | depth 10 mm | 1 | 18 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (forearmL) | depth 8 mm | 7 | 396-402,426,438-444,480,498 |  |
| needle:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 11 | 480-540 |  |
| rat_prop | high | obj:plate_egg | rat:scallion_cut | plate_egg / scallion_cut (hips) | depth 10 mm | 1 | 336 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 12 | 90,102,120,138-144,156-168,180-186,198-2… |  |
| rat_prop | high | obj:ice_bath | rat:scorer | prop_ice_bath_merged_MAT_atlas_2 / scorer (chest) | depth 9 mm | 1 | 90 |  |
| rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (head/hips) | depth 9 mm | 1 | 516 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_b | peeler_2 / porter_b (hips/head) | depth 9 mm | 1 | 516 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (ear_01R) | depth 9 mm | 1 | 258 |  |
| rat_prop | high | obj:wok_eggs | rat:taster | scrambled_egg / taster (head) | depth 9 mm | 1 | 366 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_MAT_atlas_2 / peeler_1 (upper_armR) | depth 9 mm | 1 | 174 |  |
| poke:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 11 | 61.4-79.5 |  |
| poke:rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (forearmL) | depth 9 mm | 2 | 70-71.5 |  |
| rat_prop | high | obj:pot | rat:cracker_1 | prop_pot_merged_MAT_atlas_2 / cracker_1 (head) | depth 9 mm | 1 | 48 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (ear_01L) | depth 9 mm | 1 | 306 |  |
| held_vs_surface | high | kitchen | obj:dish_whites | kitchen_counter / dish_whites | depth 9 mm | 1 | 366 |  |
| needle:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 1 | 120 |  |
| needle:held_vs_surface | high | kitchen | obj:tomato_3 | kitchen_counter / tom_scored_skin | depth 6 mm | 10 | 126-180 |  |
| rat_prop | high | prop:prop_oil | rat:blancher | prop_oil_merged_MAT_atlas_2 / blancher (hips) | depth 9 mm | 1 | 90 |  |
| held_vs_surface | high | kitchen | obj:bowl_3 | kitchen_cabinets / bowl_3 | depth 9 mm | 1 | 570 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (forearmR) | depth 9 mm | 1 | 534 |  |
| poke:rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (upper_armL) | depth 9 mm | 1 | 79.5 |  |
| poke:rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (tail_14) | depth 5 mm | 11 | 61.4-80.5 |  |
| rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (hips/shinR) | depth 9 mm | 1 | 492 |  |
| needle:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 11 | 480-540 |  |
| rat_prop | high | obj:brush | rat:cracker_2 | brush / cracker_2 (hips) | depth 8 mm | 1 | 510 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (footL) | depth 8 mm | 1 | 76.4 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 8 mm | 3 | 0-12 |  |
| rat_prop | high | prop:prop_scallion_board | rat:scallion_cut | scallion_board / scallion_cut (forearmL) | depth 6 mm | 9 | 138,198,216,246,264,294,414,432-438 |  |
| rat_prop | high | obj:wok | rat:plater | prop_wok_merged_MAT_atlas_2 / plater (thighL) | depth 8 mm | 1 | 468 |  |
| needle:rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (forearmL) | depth 8 mm | 1 | 120 |  |
| poke:held_vs_surface | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_scored_skin | depth 8 mm | 3 | 70.5-75 |  |
| poke:rat_prop | high | obj:egg_4 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 8 mm | 1 | 80.5 |  |
| held_vs_surface | high | obj:carton | obj:pot | carton / prop_pot_merged_MAT_atlas_2 | depth 8 mm | 1 | 378 |  |
| held_vs_surface | high | obj:compost | prop:prop_garlic | compost_bowl / prop_garlic_merged_FOOD_atlas_6 | depth 8 mm | 1 | 552 |  |
| poke:rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (forearmL) | depth 7 mm | 4 | 61.4-63.5 |  |
| needle:rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (tail_11) | depth 7 mm | 4 | 492,516,534-540 |  |
| poke:rat_prop | high | obj:ice_bath | rat:peeler_2 | prop_ice_bath_merged_MAT_atlas_2 / peeler_2 (tail_01) | depth 8 mm | 2 | 67.4-67.5 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 3 | 0-12 |  |
| rat_prop | high | obj:tomato_2 | rat:scorer | tom_scored_skin / scorer (tail_05) | depth 7 mm | 2 | 78,282 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (shoulderR) | depth 8 mm | 1 | 27.5 |  |
| poke:rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (finger_3_02R) | depth 7 mm | 2 | 69.4-69.5 |  |
| needle:prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 11 | 300-360 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 1 | 18 |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (upper_armR) | depth 8 mm | 1 | 540 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_13) | depth 6 mm | 4 | 6-24 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 3 | 0-12 |  |
| rat_prop | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (spine_01) | depth 7 mm | 2 | 324,396 |  |
| held_vs_holder | high | obj:compost | rat:porter_a | compost_bowl / porter_a (ear_01R) | depth 7 mm | 1 | 552 |  |
| needle:rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (forearmL) | depth 7 mm | 1 | 480 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 2 | 156-162 |  |
| held_vs_surface | high | obj:bowl_2 | obj:dish_greens | bowl_2 / dish_greens | depth 7 mm | 1 | 480 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 7 mm | 1 | 234 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (ear_01R) | depth 7 mm | 1 | 366 |  |
| rat_prop | high | obj:pot | rat:scallion_cut | prop_pot_merged_MAT_atlas_2 / scallion_cut (head) | depth 7 mm | 1 | 384 |  |
| rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged_MAT_atlas_2 / seasoner (spine_02) | depth 7 mm | 1 | 144 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 1 | 192 |  |
| rat_prop | high | obj:bowl_3 | rat:cracker_2 | bowl_3 / cracker_2 (thighL) | depth 7 mm | 1 | 516 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 7 mm | 1 | 120 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 7 mm | 1 | 234 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_a_merged_MAT_atlas_2 / porter_b (toeL) | depth 6 mm | 2 | 27.5,79.5 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 7 mm | 1 | 120 |  |
| needle:rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_b_merged_MAT_atlas_2 / porter_b (forearmL) | depth 7 mm | 1 | 480 |  |
| rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (hips) | depth 7 mm | 1 | 84 |  |
| held_vs_surface | high | obj:tomato_3 | prop:stand_reader | tom_blanched_skin / stand_reader_merged_MAT_atlas_2 | depth 7 mm | 1 | 216 |  |
| rat_prop | high | obj:egg_2 | rat:chopper | egg_cracked / chopper (tail_05) | depth 7 mm | 1 | 294 |  |
| poke:rat_prop | high | prop:prop_candle | rat:peeler_1 | candle_wax / peeler_1 (spine_01) | depth 7 mm | 1 | 62.4 |  |
| poke:rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_13) | depth 6 mm | 2 | 24.4-25 |  |
| rat_rat | high | rat:peeler_1 | rat:scorer | peeler_1 / scorer (spine_01/head) | depth 6 mm | 1 | 54 |  |
| poke:rat_prop | high | obj:carton | rat:cracker_1 | carton / cracker_1 (forearmL) | depth 6 mm | 1 | 79.5 |  |
| needle:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footL) | depth 6 mm | 1 | 480 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01L) | depth 6 mm | 1 | 48 |  |
| rat_prop | high | obj:tomato_1 | rat:blancher | tom_scored_skin / blancher (shinL) | depth 6 mm | 1 | 96 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_quartered_1_1 | depth 6 mm | 1 | 294 |  |
| rat_prop | high | misc:letterboard | rat:porter_b | ? / porter_b (thighR) | depth 6 mm | 1 | 372 |  |
| needle:rat_prop | high | obj:ladle | rat:blancher | dyn_ladle_merged_MAT_atlas_2 / blancher (hips) | depth 6 mm | 1 | 342 |  |
| rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (forearmL/tail_13) | depth 6 mm | 1 | 228 |  |
| rat_prop | high | obj:egg_3 | rat:chopper | egg_cracked / chopper (tail_03) | depth 6 mm | 1 | 294 |  |
| poke:rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (shoulderL) | depth 5 mm | 4 | 61.4-63.5 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (head) | depth 6 mm | 3 | 162,300,342 |  |
| poke:rat_prop | high | prop:prop_scallion_dishes | rat:scallion_wash | prop_scallion_dishes_merged_MAT_atlas_2 / scallion_wash (footR) | depth 6 mm | 3 | 61.4-63 |  |
| poke:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 4 | 24.4-27.5 |  |
| held_vs_surface | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 6 mm | 1 | 396 |  |
| rat_prop | high | prop:stand_chef | rat:chef | stand_chef_merged_MAT_atlas_2 / chef (tail_01) | depth 6 mm | 1 | 414 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (shoulderL) | depth 6 mm | 1 | 60 |  |
| needle:rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (forearmL) | depth 6 mm | 1 | 120 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 5 | 276-300 |  |
| rat_prop | high | misc:posters | rat:plater | ? / plater (ear_01R) | depth 6 mm | 1 | 486 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 1 | 54 |  |
| held_vs_surface | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_scored_skin | depth 5 mm | 1 | 72 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (thighL) | depth 5 mm | 1 | 468 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:cracker_2 | tom_scored_skin / cracker_2 (tail_14) | depth 5 mm | 1 | 77.4 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 2 | 324,336 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 1 | 234 |  |
| rat_prop | high | obj:egg_1 | rat:scorer | egg_whole / scorer (tail_08) | depth 5 mm | 1 | 276 |  |
| rat_prop | high | obj:oil_dish | rat:blancher | oil_dish / blancher (tail_10) | depth 5 mm | 1 | 510 |  |
| needle:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 5 mm | 1 | 120 |  |
| prop_prop | high | obj:carton | obj:tomato_1 | carton / tom_halved_0_2 | depth 5 mm | 1 | 288 |  |
| held_vs_holder | high | obj:plating_spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 5 mm | 1 | 438 |  |
| rat_prop | high | obj:egg_3 | rat:blancher | egg_whole / blancher (thighR) | depth 5 mm | 1 | 48 |  |
| prop_prop | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 1 | 318 |  |
| needle:rat_prop | high | obj:oil_dish | rat:chopper | oil_dish / chopper (toeL) | depth 5 mm | 1 | 540 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (forearmL) | depth 5 mm | 1 | 372 |  |
| rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_b_merged_MAT_atlas_2 / noodle_cook (forearmL) | depth 5 mm | 1 | 24 |  |
| held_vs_surface | high | obj:egg_bowl | prop:stand_chef | egg_bowl / stand_chef_merged_MAT_atlas_2 | depth 5 mm | 1 | 306 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_MAT_atlas_2 / porter_b (tail_11) | depth 5 mm | 1 | 384 |  |
| held_vs_surface | high | obj:pot | prop:prop_jars | prop_pot_merged_MAT_atlas_2 / prop_jars_merged_FOOD_atlas | depth 5 mm | 1 | 384 |  |
| poke:held_vs_surface | high | obj:pot | prop:stand_noodle_cook | prop_pot_merged_MAT_atlas_2 / stand_noodle_cook_body | depth 5 mm | 1 | 63.5 |  |
| rat_prop | high | obj:egg_4 | rat:chopper | egg_whole / chopper (tail_03) | depth 5 mm | 1 | 294 |  |
| held_vs_surface | high | obj:bowl_2 | obj:bowl_3 | bowl_2 / bowl_3 | depth 5 mm | 1 | 300 |  |
| rat_prop | high | obj:plating_spider | rat:peeler_1 | dyn_spider_merged_MAT_atlas_2 / peeler_1 (thighL) | depth 5 mm | 1 | 438 |  |
| rat_prop | high | obj:ice_bath | rat:plater | prop_ice_bath_merged_MAT_atlas_2 / plater (ear_01L) | depth 5 mm | 1 | 474 |  |
| needle:rat_prop | high | prop:prop_fruit_bowl | rat:peeler_1 | prop_fruit_bowl_merged_MAT_atlas_2 / peeler_1 (tail_13) | depth 5 mm | 1 | 162 |  |
| needle:held_vs_surface | high | obj:bowl_2 | obj:bowl_3 | bowl_2 / bowl_3 | depth 5 mm | 1 | 300 |  |
| rat_prop | high | prop:prop_dish_rack | rat:porter_a | prop_dish_rack_merged_MAT_atlas_2 / porter_a (spine_02) | depth 5 mm | 1 | 258 |  |
| rat_prop | high | prop:prop_dish_rack | rat:scallion_wash | prop_dish_rack_merged_MAT_atlas_2 / scallion_wash (toeL) | depth 5 mm | 1 | 552 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:scallion_wash | prop_scallion_dishes_merged_MAT_atlas_2 / scallion_wash (footR) | depth 4 mm | 2 | 60-66 |  |
| rat_rat | high | rat:scallion_cut | rat:taster | scallion_cut / taster (head/forearmR) | depth 5 mm | 1 | 516 |  |
| poke:rat_prop | high | prop:prop_scallion_dishes | rat:scallion_cut | prop_scallion_dishes_merged_MAT_atlas_2 / scallion_cut (forearmR) | depth 5 mm | 1 | 67.4 |  |
| prop_prop | high | obj:plating_spider | prop:prop_dish_rack | dyn_spider_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 4 mm | 1 | 30 |  |
| rat_prop | high | obj:bowl_2 | rat:cracker_1 | bowl_2 / cracker_1 (spine_01) | depth 4 mm | 1 | 282 |  |
| rat_prop | high | obj:compost | rat:noodle_cook | compost_bowl / noodle_cook (ear_01R) | depth 4 mm | 1 | 540 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (tail_07) | depth 4 mm | 1 | 120 |  |
| prop_prop | high | obj:noodles | prop:prop_dish_rack | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_dish_rack_merged_MAT_atlas_2 | depth 4 mm | 1 | 390 |  |
| poke:held_vs_surface | high | kitchen | obj:scallion_knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 4 mm | 1 | 63 |  |
| poke:rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (tail_05) | depth 4 mm | 1 | 67.5 |  |
| poke:held_vs_surface | high | obj:tasting_spoon | obj:tomato_1 | tasting_spoon / tom_scored_skin | depth 4 mm | 1 | 68 |  |
| held_vs_surface | high | obj:egg_bowl | obj:wok | egg_bowl / prop_wok_merged_MAT_atlas_2 | depth 4 mm | 1 | 318 |  |
| rat_rat | high | rat:porter_a | rat:scallion_cut | porter_a / scallion_cut (thighL/hips) | depth 4 mm | 1 | 384 |  |
| needle:held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_scored_skin / scorer (shinL) | depth 4 mm | 1 | 126 |  |
| poke:rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (toeL) | depth 4 mm | 1 | 65 |  |
| needle:no_support | high | rat:blancher |  |  |  | 10 | 126-180 |  |
| needle:rat_stacked | high | rat:blancher | rat:noodle_cook |  | dist 0.029 m | 10 | 306-360 |  |
| needle:no_support | high | rat:plater |  |  |  | 10 | 486-540 |  |
| rat_stacked | high | rat:blancher | rat:porter_b |  | dist 0.0094 m | 1 | 18 |  |
| rat_stacked | high | rat:taster | rat:cracker_1 |  | dist 0.0309 m | 1 | 324 |  |
| needle:no_support | high | rat:scorer |  |  |  | 1 | 180 |  |
| static_prop_prop | high | kitchen | prop:prop_shelf_dressing | kitchen_cabinets / prop_shelf_dressing_merged_FOOD_atlas_ds_8 | depth 18 mm | 3 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_basil | kitchen_wall / prop_basil_merged_FOOD_atlas_ds_8 | depth 12 mm | 2 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_rainwear | kitchen_wall / prop_rainwear_merged_MAT_atlas_2 | depth 12 mm | 1 | 0 |  |
| rat_prop | verify | kitchen | rat:porter_a | fridge_door_l / porter_a (head) | depth 17 mm | 28 | 6-12,24-30,60-84,120,144,180,216,234,252… |  |
| rat_overlap | high | rat:scorer | rat:chopper |  | dist 0.0205 m | 1 | 36 |  |
| rat_overlap | high | rat:taster | rat:chopper |  | dist 0.02 m | 1 | 90 |  |
| prop_prop | verify | kitchen | obj:egg_1 | compost_bin_lid / egg_whole | depth 13 mm | 9 | 546-594 |  |
| prop_prop | verify | kitchen | obj:egg_2 | compost_bin_lid / egg_whole | depth 13 mm | 9 | 546-594 |  |
| prop_prop | verify | kitchen | obj:egg_3 | compost_bin_lid / egg_whole | depth 13 mm | 9 | 546-594 |  |
| prop_prop | verify | kitchen | obj:egg_4 | compost_bin_lid / egg_whole | depth 13 mm | 9 | 546-594 |  |
| zfight_hint | high | kitchen | prop:prop_cookbooks | kitchen_room / prop_cookbooks_merged_MAT_atlas_2 |  | 1 | undefined |  |

## Allowlisted
- prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (49)
- prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (69)
- prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (73)
- prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (50)
- prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (49)
- needle:held_vs_holder obj:bowl_3 / rat:porter_b: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (4)
- held_vs_surface obj:bowl_1 / obj:plating_spider: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- rat_prop obj:bowl_1 / rat:cracker_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- needle:prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (33)
- prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (73)
- prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (69)
- prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (78)
- prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- needle:prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- needle:prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_holder obj:bowl_1 / rat:scallion_wash: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (11)
- prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (69)
- prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- needle:prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_surface obj:plating_spider / obj:pot: §gate (b): authored hand/tool contact only: tool tip in its vessel (4)
- prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (60)
- needle:prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- poke:held_vs_surface obj:ice_bath / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (4)
- needle:prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (33)
- needle:prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (33)
- needle:prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (11)
- needle:prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (11)
- needle:prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- needle:held_vs_holder obj:oil_dish / rat:taster: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_surface obj:ice_bath / obj:tomato_2: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_holder obj:oil_dish / rat:taster: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:bowl_1 / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- rat_prop obj:tomato_3 / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:oil_dish / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:oil_dish / rat:chef: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:bowl_2 / rat:chopper: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- prop_prop obj:bowl_1 / obj:noodle_clump_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
- rat_prop obj:tomato_3 / rat:peeler_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- rat_prop obj:tomato_3 / rat:scorer: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:held_vs_surface obj:pot / obj:spider: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- needle:prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_surface obj:pot / obj:spider: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- needle:prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_surface obj:dish_whites / obj:tasting_spoon: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- poke:held_vs_surface obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (4)
- poke:prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (4)
- needle:prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_holder obj:bowl_2 / rat:porter_b: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:rat_prop obj:tomato_1 / rat:plater: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- held_vs_surface obj:ice_bath / obj:tomato_3: §gate (b): authored hand/tool contact only: food in its vessel (1)
- poke:rat_prop obj:egg_2 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:pot / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
- needle:prop_prop obj:pot / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
- prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (5)
- held_vs_holder obj:bowl_3 / rat:porter_b: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (4)
- held_vs_surface obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- poke:prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (10)
- poke:rat_prop obj:carton / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (11)
- rat_prop obj:tomato_1 / rat:chopper: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:rat_prop obj:tomato_1 / rat:chopper: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:pot / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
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
