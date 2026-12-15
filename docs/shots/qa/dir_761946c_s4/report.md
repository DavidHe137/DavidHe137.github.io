# QA audit: dir_761946c_s4

- commit: `761946c HEAD`, quality=low, every 4 s over 0-700 s, cams default,counter; runtime 338 s
- **FAIL**: 456 open issue groups (rat_prop 186, poke:obj_float 1, obj_float 3, poke:rat_prop 38, held_vs_surface 24, rat_float 8, rat_sunk 18, poke:rat_float 3, poke:rat_sunk 4, poke:held_vs_surface 14, needle:held_vs_surface 4, needle:rat_prop 21, needle:prop_prop 5, rat_rat 31, held_vs_holder 37, prop_prop 27, poke:rat_rat 7, poke:held_vs_holder 2, poke:prop_prop 5, needle:rat_rat 7, needle:obj_float 1, needle:held_vs_holder 2, static_prop_prop 3, rat_overlap 3, poke:rat_overlap 1, zfight_hint 1); 74 allowlisted
- **DONE gate: NOT MET**: 218 episode failures {"visible >= 10 mm":163,"prop inside furniture":26,"float/sunk >= 10 mm":29}, render 0, page errors 0, director warnings 0, pokes not reacting 0 (full list: [gate_failures.md](gate_failures.md))
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=140,350,560, 82 samples through the break (issues tagged scenario); pokes cracker_2x1@76 platerx1@73 scallion_washx1@78 porter_bx1@27 porter_ax1@81 scorerx1@84 cracker_1x4@89
- contact sheets: [default 0-672](sheet_default_01.jpg) · [counter 0-672](sheet_counter_01.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 361 (plus 210 hidden ones ≥ 1 cm, 745 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | rat_prop | obj:bowl_2 | rat:chopper | 552-616 | 68 / 68 | 25 mm | default | bowl_2 / chopper (tail_03) | [crop](episodes/01_rat_prop_obj-bowl_2_rat-chopper_t616.jpg) |
| 2 | obj_float | obj:plate_egg |  | 416-696 | 284 / 284 | 12 mm | default |  | [crop](episodes/02_obj_float_obj-plate_egg__t696.jpg) |
| 3 | obj_float | obj:scallions |  | 48-64 | 20 / 20 | 46 mm | wide |  | [crop](episodes/03_obj_float_obj-scallions__t64.jpg) |
| 4 | needle:rat_prop | obj:bowl_2 | rat:chopper | 560-620 | 64 / 64 | 20 mm | default | bowl_2 / chopper (thighL) | [crop](episodes/04_needle-rat_prop_obj-bowl_2_rat-chopper_t584.jpg) |
| 5 | needle:rat_prop | obj:bowl_1 | rat:scallion_cut | 560-620 | 64 / 64 | 15 mm | default,wide | bowl_1 / scallion_cut (thighR) | [crop](episodes/05_needle-rat_prop_obj-bowl_1_rat-scallion_cut_t600.jpg) |
| 6 | rat_prop | kitchen | rat:blancher | 16-28 | 12 / 16 | 32 mm | wide,default | kitchen_cabinets / blancher (head) | [crop](episodes/06_rat_prop_kitchen_rat-blancher_t24.jpg) |
| 7 | rat_sunk | rat:scallion_cut | obj:bowl_1 | 364-364 | 4 / 4 | 54 mm | default,counter,wide |  | [crop](episodes/07_rat_sunk_rat-scallion_cut_obj-bowl_1_t364.jpg) |
| 8 | rat_sunk | rat:seasoner | obj:ice_bath | 192-192 | 4 / 4 | 53 mm | wide |  / prop_ice_bath_merged_MAT_atlas_2 | [crop](episodes/08_rat_sunk_rat-seasoner_obj-ice_bath_t192.jpg) |
| 9 | needle:rat_rat | rat:chef | rat:chopper | 354-410 | 60 / 60 | 13 mm | default,wide | chef / chopper (thighR/ear_01L) | [crop](episodes/09_needle-rat_rat_rat-chef_rat-chopper_t398.jpg) |
| 10 | rat_prop | obj:bowl_3 | rat:scallion_cut | 500-508 | 4 / 12 | 50 mm | default | bowl_3 / scallion_cut (head) | [crop](episodes/10_rat_prop_obj-bowl_3_rat-scallion_cut_t500.jpg) |
| 11 | needle:obj_float | obj:plate_egg |  | 560-620 | 64 / 64 | 12 mm | default |  | [crop](episodes/11_needle-obj_float_obj-plate_egg__t620.jpg) |
| 12 | rat_prop | obj:pot | rat:noodle_cook | 316-352 | 36 / 40 | 16 mm | default | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | [crop](episodes/12_rat_prop_obj-pot_rat-noodle_cook_t340.jpg) |
| 13 | poke:rat_prop | kitchen | rat:noodle_cook | 73.4-95.5 | 52 / 26.1 | 13 mm | default,wide | kitchen_counter / noodle_cook (upper_armL) | [crop](episodes/13_poke-rat_prop_kitchen_rat-noodle_cook_t85.jpg) |
| 14 | rat_prop | kitchen | rat:plater | 552-556 | 8 / 8 | 32 mm | default,wide | kitchen_cabinets / plater (tail_05) | [crop](episodes/14_rat_prop_kitchen_rat-plater_t556.jpg) |
| 15 | rat_prop | obj:bowl_1 | rat:scallion_cut | 552-568 | 20 / 20 | 20 mm | default,wide | bowl_1 / scallion_cut (thighR) | [crop](episodes/15_rat_prop_obj-bowl_1_rat-scallion_cut_t564.jpg) |
| 16 | rat_sunk | rat:porter_a | obj:wok | 360-360 | 4 / 4 | 44 mm | default,wide |  / prop_wok_merged_MAT_atlas_2 | [crop](episodes/16_rat_sunk_rat-porter_a_obj-wok_t360.jpg) |
| 17 | rat_prop | obj:wok_spoon | rat:peeler_2 | 252-260 | 12 / 12 | 25 mm | default,counter,wide | spoon / peeler_2 (hips) | [crop](episodes/17_rat_prop_obj-wok_spoon_rat-peeler_2_t252.jpg) |
| 18 | rat_prop | obj:bowl_2 | rat:blancher | 580-600 | 20 / 24 | 19 mm | default,wide,counter | bowl_2 / blancher (ear_01L) | [crop](episodes/18_rat_prop_obj-bowl_2_rat-blancher_t580.jpg) |
| 19 | rat_prop | kitchen | rat:noodle_cook | 4-8 | 8 / 8 | 29 mm | default,wide | kitchen_cabinets / noodle_cook (tail_03) | [crop](episodes/19_rat_prop_kitchen_rat-noodle_cook_t8.jpg) |
| 20 | needle:rat_prop | kitchen | rat:seasoner | 144-200 | 56 / 60 | 10 mm | default,counter,wide | kitchen_cabinets / seasoner (neck) | [crop](episodes/20_needle-rat_prop_kitchen_rat-seasoner_t196.jpg) |
| 21 | poke:rat_rat | rat:blancher | rat:porter_a | 75.5-76.5 | 12 / 5 | 22 mm | default,counter,wide | blancher / porter_a (hips/forearmR) | [crop](episodes/21_poke-rat_rat_rat-blancher_rat-porter_a_t75.5.jpg) |
| 22 | rat_prop | obj:bowl_3 | rat:porter_a | 372-372 | 4 / 4 | 37 mm | default | bowl_3 / porter_a (shinR) | [crop](episodes/22_rat_prop_obj-bowl_3_rat-porter_a_t372.jpg) |
| 23 | rat_sunk | rat:scorer | obj:compost | 32-32 | 4 / 4 | 37 mm | default,wide |  / compost_bowl | [crop](episodes/23_rat_sunk_rat-scorer_obj-compost_t32.jpg) |
| 24 | rat_prop | obj:spider | rat:plater | 540-548 | 8 / 12 | 25 mm | default | spider_basket / plater (hips) | [crop](episodes/24_rat_prop_obj-spider_rat-plater_t544.jpg) |
| 25 | rat_sunk | rat:chef | kitchen | 432-432 | 4 / 4 | 35 mm | wide |  / kitchen_cabinets | [crop](episodes/25_rat_sunk_rat-chef_kitchen_t432.jpg) |
| 26 | rat_prop | obj:bowl_3 | rat:noodle_cook | 588-588 | 4 / 4 | 34 mm | default,counter,wide | bowl_3 / noodle_cook (ear_01L) | [crop](episodes/26_rat_prop_obj-bowl_3_rat-noodle_cook_t588.jpg) |
| 27 | rat_prop | obj:bowl_1 | rat:scallion_cut | 472-472 | 4 / 4 | 31 mm | default | bowl_1 / scallion_cut (upper_armL) | [crop](episodes/27_rat_prop_obj-bowl_1_rat-scallion_cut_t472.jpg) |
| 28 | rat_prop | obj:spider | rat:plater | 484-484 | 4 / 4 | 31 mm | default | spider_basket / plater (hips) | [crop](episodes/28_rat_prop_obj-spider_rat-plater_t484.jpg) |
| 29 | poke:rat_rat | rat:cracker_1 | rat:cracker_2 | 83.5-95.5 | 20 / 16 | 14 mm | default,counter,wide | cracker_1 / cracker_2 (spine_01/ear_01R) | [crop](episodes/29_poke-rat_rat_rat-cracker_1_rat-cracker_2_t95.5.jpg) |
| 30 | rat_prop | obj:bowl_2 | rat:blancher | 612-616 | 8 / 8 | 21 mm | default,counter,wide | bowl_2 / blancher (ear_01L) | [crop](episodes/30_rat_prop_obj-bowl_2_rat-blancher_t616.jpg) |
| 31 | rat_prop | kitchen | rat:blancher | 240-552 | 4 / 316 | 30 mm | default,wide | kitchen_cabinets / blancher (tail_03) | [crop](episodes/31_rat_prop_kitchen_rat-blancher_t552.jpg) |
| 32 | rat_rat | rat:chef | rat:cracker_1 | 404-408 | 8 / 8 | 21 mm | default,wide | chef / cracker_1 (spine_01/ear_01L) | [crop](episodes/32_rat_rat_rat-chef_rat-cracker_1_t404.jpg) |
| 33 | rat_sunk | rat:blancher | obj:wok | 84-84 | 4 / 4 | 29 mm | default |  / prop_wok_merged_MAT_atlas_2 | [crop](episodes/33_rat_sunk_rat-blancher_obj-wok_t84.jpg) |
| 34 | poke:rat_prop | misc:letterboard | rat:chopper | 80.5-92.4 | 32 / 15.9 | 10 mm | default,counter,wide | ? / chopper (head) | [crop](episodes/34_poke-rat_prop_misc-letterboard_rat-chopper_t92.4.jpg) |
| 35 | rat_rat | rat:chopper | rat:seasoner | 420-420 | 4 / 4 | 28 mm | default,wide | chopper / seasoner (head/hips) | [crop](episodes/35_rat_rat_rat-chopper_rat-seasoner_t420.jpg) |
| 36 | poke:rat_prop | obj:egg_bowl | rat:blancher | 76.4-78.5 | 12 / 6.1 | 16 mm | default | egg_bowl / blancher (hips) | [crop](episodes/36_poke-rat_prop_obj-egg_bowl_rat-blancher_t78.4.jpg) |
| 37 | needle:rat_prop | obj:tasting_spoon | rat:scallion_cut | 354-410 | 60 / 60 | 7 mm | default | tasting_spoon / scallion_cut (shinR) |  |
| 38 | rat_prop | obj:bowl_3 | rat:scallion_cut | 384-384 | 4 / 4 | 27 mm | default,counter,wide | bowl_3 / scallion_cut (ear_01R) | [crop](episodes/37_rat_prop_obj-bowl_3_rat-scallion_cut_t384.jpg) |
| 39 | rat_prop | obj:wok_eggs | rat:porter_a | 364-364 | 4 / 4 | 27 mm | default | scrambled_egg / porter_a (spine_01) | [crop](episodes/38_rat_prop_obj-wok_eggs_rat-porter_a_t364.jpg) |
| 40 | needle:rat_prop | prop:stand_noodle_cook | rat:porter_a | 350-350 | 4 / 4 | 26 mm | default | stand_noodle_cook_body / porter_a (head) | [crop](episodes/39_needle-rat_prop_prop-stand_noodle_cook_rat-porter_a_t350.jpg) |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (head) | depth 32 mm | 96 | 0,16,24-28,88-96,128,148,168,180,188,208… |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (tail_03) | depth 29 mm | 50 | 4-8,84-100,112-116,128,136,144-152,172-2… |  |
| poke:obj_float | high | obj:spider |  |  | gap 38 mm | 34 | 27.4-30.5,73.4-95.5 |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 26 mm | 58 | 0-4,16,44,96-308 |  |
| obj_float | high | obj:spider |  |  | gap 38 mm | 25 | 0-96 |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (ear_01R) | depth 31 mm | 29 | 4,36,44,56,64,72,84,92,104,116,144,152,1… |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 22 mm | 53 | 320-328,336-344,352-460,468-504,512-544 |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 12 | 0-24,48-64 |  |
| poke:rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (shinL) | depth 36 mm | 8 | 89.4-93 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (thighR) | depth 33 mm | 9 | 40,100,128,140,168,180,208,220,676 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (shinR) | depth 43 mm | 7 | 364,472,552-568 |  |
| rat_prop | high | kitchen | rat:plater | kitchen_cabinets / plater (tail_05) | depth 32 mm | 9 | 400-404,480,512-516,540,552-556,592 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (head) | depth 50 mm | 4 | 384,500,508,548 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (ear_01R) | depth 43 mm | 3 | 272,372,592 |  |
| held_vs_surface | high | kitchen | obj:wok_spoon | kitchen_counter / spoon | depth 41 mm | 3 | 424-432 |  |
| rat_float | high | rat:porter_a | kitchen |  / fridge_interior_4 | gap 210 mm | 2 | 24,364 |  |
| rat_float | high | rat:porter_b | kitchen |  / fridge_interior_4 | gap 210 mm | 2 | 28,384 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (shinR) | depth 47 mm | 2 | 272,368 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (shinL) | depth 34 mm | 2 | 352-356 |  |
| rat_sunk | high | rat:scallion_cut | obj:bowl_1 |  | depth 54 mm | 2 | 364,472 |  |
| rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (ear_01L) | depth 35 mm | 2 | 496,548 |  |
| poke:rat_float | high | rat:porter_b | kitchen |  / fridge_interior_4 | gap 210 mm | 2 | 27.4-28 |  |
| rat_prop | high | prop:stand_blancher | rat:porter_b | stand_blancher_body / porter_b (ear_01R) | depth 34 mm | 1 | 12 |  |
| rat_sunk | high | rat:scorer | obj:compost |  / compost_bowl | depth 37 mm | 1 | 32 |  |
| rat_sunk | high | rat:seasoner | obj:ice_bath |  / prop_ice_bath_merged_MAT_atlas_2 | depth 53 mm | 1 | 192 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (ear_01R) | depth 44 mm | 1 | 272 |  |
| rat_sunk | high | rat:scorer | obj:tomato_1 |  / tom_halved_1_1 | depth 52 mm | 1 | 308 |  |
| rat_sunk | high | rat:porter_a | obj:wok |  / prop_wok_merged_MAT_atlas_2 | depth 44 mm | 1 | 360 |  |
| rat_float | high | rat:porter_b | obj:compost |  / compost_contents | gap 46 mm | 1 | 376 |  |
| rat_sunk | high | rat:porter_a | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 49 mm | 1 | 388 |  |
| rat_sunk | high | rat:chef | kitchen |  / kitchen_cabinets | depth 35 mm | 1 | 432 |  |
| rat_sunk | high | rat:plater | obj:wok |  / wok_egg_final | depth 51 mm | 1 | 500 |  |
| rat_float | high | rat:plater | kitchen |  / kitchen_counter | gap 38 mm | 1 | 548 |  |
| rat_sunk | high | rat:peeler_2 | kitchen |  / kitchen_counter | depth 43 mm | 1 | 576 |  |
| rat_prop | high | obj:bowl_1 | rat:noodle_cook | bowl_1 / noodle_cook (shoulderR) | depth 49 mm | 1 | 576 |  |
| rat_prop | high | obj:bowl_3 | rat:noodle_cook | bowl_3 / noodle_cook (ear_01L) | depth 34 mm | 1 | 588 |  |
| rat_prop | high | obj:bowl_1 | rat:seasoner | bowl_1 / seasoner (chest) | depth 34 mm | 1 | 608 |  |
| rat_prop | high | obj:bowl_2 | rat:seasoner | bowl_2 / seasoner (upper_armR) | depth 50 mm | 1 | 636 |  |
| poke:rat_sunk | high | rat:noodle_cook | misc:posters |  | depth 59 mm | 1 | 74 |  |
| poke:held_vs_surface | high | obj:scallions | prop:prop_egg_carton | scal_whole_stalks / carton_lid | depth 39 mm | 1 | 27.4 |  |
| poke:rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 50 mm | 1 | 94.5 |  |
| rat_prop | high | obj:spider | rat:plater | spider_basket / plater (hips) | depth 31 mm | 6 | 64,76,484,540-548 |  |
| held_vs_surface | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 32 mm | 1 | 596 |  |
| rat_prop | high | prop:prop_bowls | rat:plater | prop_bowls_merged_MAT_atlas_2 / plater (hips) | depth 30 mm | 3 | 484,544-548 |  |
| rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (hips) | depth 25 mm | 17 | 552-616 |  |
| poke:rat_float | high | rat:noodle_cook | kitchen |  / kitchen_counter | gap 30 mm | 1 | 73.4 |  |
| needle:held_vs_surface | high | obj:spider | prop:prop_bowls | spider_basket / prop_bowls_merged_MAT_atlas_2 | depth 25 mm | 15 | 144-200 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 16 mm | 41 | 40-44,52-64,72-104,112,120,128-132,140,1… |  |
| needle:rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 24 mm | 16 | 350-410 |  |
| obj_float | high | obj:plate_egg |  |  | gap 12 mm | 71 | 416-696 |  |
| rat_sunk | high | rat:blancher | obj:wok |  / prop_wok_merged_MAT_atlas_2 | depth 29 mm | 1 | 84 |  |
| needle:prop_prop | high | obj:tomato_1 | prop:prop_bowls | tom_blanched_skin / prop_bowls_merged_MAT_atlas_2 | depth 24 mm | 15 | 144-200 |  |
| rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (head/hips) | depth 28 mm | 1 | 420 |  |
| needle:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 23 mm | 16 | 140-200 |  |
| rat_sunk | high | rat:porter_b | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 28 mm | 1 | 272 |  |
| rat_sunk | high | rat:plater | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 28 mm | 1 | 468 |  |
| poke:rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (hips) | depth 27 mm | 4 | 78.5-80.5 |  |
| rat_rat | high | rat:blancher | rat:plater | blancher / plater (hips/tail_05) | depth 25 mm | 7 | 100,128,140,168,180,208,220 |  |
| rat_prop | high | obj:wok_eggs | rat:porter_a | scrambled_egg / porter_a (spine_01) | depth 27 mm | 1 | 364 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 25 mm | 6 | 172-176,212,252-260 |  |
| poke:held_vs_surface | high | kitchen | obj:scallions | kitchen_cabinets / scal_whole_leaves | depth 26 mm | 2 | 29.5-30.5 |  |
| poke:rat_prop | high | obj:spider | rat:porter_a | spider_basket / porter_a (spine_01) | depth 26 mm | 2 | 27.4-28 |  |
| needle:rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (head) | depth 26 mm | 1 | 350 |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 25 mm | 3 | 472,484,496 |  |
| rat_prop | high | obj:bowl_2 | rat:blancher | bowl_2 / blancher (ear_01L) | depth 23 mm | 8 | 580-592,600,612-616,628 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (hips) | depth 24 mm | 4 | 328,336-344 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 90 | 340-696 |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (ear_01L) | depth 25 mm | 1 | 372 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (shinR) | depth 24 mm | 4 | 488,668,676,684 |  |
| rat_rat | high | rat:plater | rat:seasoner | plater / seasoner (spine_02/hips) | depth 25 mm | 1 | 508 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (thighL) | depth 20 mm | 16 | 560-620 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (hips) | depth 25 mm | 1 | 72 |  |
| rat_prop | high | obj:bowl_2 | rat:scallion_wash | bowl_2 / scallion_wash (shinL) | depth 25 mm | 1 | 612 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (neck) | depth 24 mm | 2 | 4-8 |  |
| rat_prop | high | prop:prop_jars | rat:porter_b | prop_jars_merged_FOOD_atlas / porter_b (tail_11) | depth 24 mm | 1 | 388 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 180-184 |  |
| poke:held_vs_surface | high | kitchen | obj:egg_2 | kitchen_counter / egg_whole | depth 23 mm | 5 | 83.5-86.5 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 220-224 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (head) | depth 24 mm | 2 | 29.5-30.5 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 160 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 200 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 240 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (hips/forearmL) | depth 24 mm | 2 | 4,36 |  |
| held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 1 | 16 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (forearmR/hips) | depth 24 mm | 2 | 328,380 |  |
| rat_prop | high | obj:colander | rat:porter_a | colander_body / porter_a (hips) | depth 24 mm | 1 | 464 |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_wash | dish_whites / scallion_wash (shinR) | depth 24 mm | 1 | 93 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 175 | 0-696 |  |
| prop_prop | high | obj:dish_greens | prop:prop_mug | dish_greens / prop_mug_merged_MAT_atlas_2 | depth 23 mm | 3 | 500-508 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 4-8 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (hips) | depth 23 mm | 4 | 352-356,364,412 |  |
| rat_prop | high | obj:oil_dish | rat:seasoner | oil_dish / seasoner (footR) | depth 23 mm | 2 | 412-416 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_a | cracker_1 / porter_a (handL/spine_01) | depth 24 mm | 1 | 364 |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (hips/head) | depth 22 mm | 6 | 8-12,20,36,348,648 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 23 mm | 1 | 0 |  |
| rat_prop | high | obj:tomato_2 | rat:scorer | tom_whole_skin / scorer (hips) | depth 23 mm | 1 | 4 |  |
| rat_float | high | rat:peeler_1 | kitchen |  / kitchen_counter | gap 23 mm | 1 | 576 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 16 mm | 22 | 73.4-94.5 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 6 | 0,300-316 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 48 | 140-200,350-410,560-620 |  |
| poke:rat_prop | high | obj:wok | rat:blancher | prop_wok_merged_MAT_atlas_2 / blancher (hips) | depth 22 mm | 4 | 83.5-85 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 14 mm | 29 | 0-4,16-20,32,40-44,84,96,112,124,144,156… |  |
| poke:held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 22 mm | 3 | 76.4-77 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_wash | bowl_3 / scallion_wash (ear_01R) | depth 23 mm | 2 | 568,612 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_1 | cracker_1 / peeler_1 (spine_01/forearmR) | depth 23 mm | 1 | 196 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (thighL) | depth 23 mm | 1 | 73.4 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (thighL) | depth 23 mm | 1 | 92 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_halved_1_1 / scorer (upper_armR) | depth 23 mm | 1 | 308 |  |
| poke:rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (hips/forearmR) | depth 22 mm | 4 | 29.5,75.5-76.5 |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 87 | 352-696 |  |
| poke:held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 8 | 76.5-79.5,92.4-93 |  |
| held_vs_surface | high | kitchen | obj:egg_3 | kitchen_counter / egg_whole | depth 23 mm | 1 | 112 |  |
| poke:held_vs_surface | high | obj:bowl_1 | obj:pot | bowl_1 / prop_pot_merged_MAT_atlas_2 | depth 22 mm | 2 | 76.5-77 |  |
| rat_prop | high | obj:dish_whites | rat:blancher | dish_whites / blancher (shinR) | depth 22 mm | 1 | 60 |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_01) | depth 22 mm | 1 | 336 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (thighL) | depth 21 mm | 4 | 332-336,408-412 |  |
| poke:rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 22 mm | 1 | 29.5 |  |
| held_vs_surface | high | kitchen | obj:egg_2 | kitchen_counter / egg_whole | depth 22 mm | 1 | 84 |  |
| held_vs_surface | high | kitchen | obj:egg_4 | kitchen_counter / egg_whole | depth 22 mm | 1 | 140 |  |
| needle:held_vs_surface | high | kitchen | obj:egg_4 | kitchen_counter / egg_whole | depth 22 mm | 1 | 140 |  |
| held_vs_surface | high | kitchen | obj:egg_1 | kitchen_counter / egg_whole | depth 22 mm | 1 | 60 |  |
| held_vs_holder | high | obj:colander | rat:plater | prop_colander_merged_MAT_atlas_2 / plater (shoulderL) | depth 21 mm | 3 | 416,460-464 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_whole_skin / tom_whole_skin | depth 22 mm | 1 | 0 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (spine_01) | depth 22 mm | 1 | 364 |  |
| rat_rat | high | rat:chopper | rat:noodle_cook | chopper / noodle_cook (spine_01/finger_1_02L) | depth 22 mm | 1 | 548 |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 90 | 0-52,392,400-696 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (spine_01/ear_01L) | depth 21 mm | 2 | 404-408 |  |
| poke:rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (spine_02) | depth 21 mm | 2 | 73.4-74 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 16 mm | 16 | 140-200 |  |
| poke:rat_prop | high | obj:towel | rat:scallion_cut | towel / scallion_cut (hips) | depth 21 mm | 1 | 74 |  |
| poke:rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 20 mm | 3 | 89.4-90.4,94.5 |  |
| rat_prop | high | obj:wok | rat:plater | wok_egg_final / plater (spine_01) | depth 20 mm | 2 | 492,500 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (thighR) | depth 21 mm | 1 | 20 |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter / peeler_1 (toeR) | depth 20 mm | 2 | 252,604 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 2 | 104,120 |  |
| rat_rat | high | rat:blancher | rat:peeler_1 | blancher / peeler_1 (hips/thighR) | depth 20 mm | 2 | 572,612 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_MAT_atlas_2 / porter_b (thighL) | depth 21 mm | 1 | 384 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (hips) | depth 20 mm | 2 | 296-300 |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 1 | 52 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 1 | 132 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (hips/thighL) | depth 19 mm | 5 | 148,320-324,336,416 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 20 mm | 2 | 128,148 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:blancher | egg_bowl / blancher (thighR) | depth 19 mm | 5 | 76.4-78.5 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (upper_armL) | depth 20 mm | 1 | 316 |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (spine_01/thighL) | depth 20 mm | 1 | 412 |  |
| rat_sunk | high | rat:peeler_1 | kitchen |  / kitchen_counter | depth 20 mm | 1 | 604 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (spine_01) | depth 19 mm | 2 | 32,40 |  |
| needle:rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (upper_armL) | depth 15 mm | 16 | 140-200 |  |
| needle:rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (thighR) | depth 15 mm | 16 | 560-620 |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_counter | gap 19 mm | 1 | 660 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_14) | depth 17 mm | 8 | 4-16,24,32,40-44 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (thighR) | depth 15 mm | 14 | 352,364-404,412,432 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (spine_02/ear_01L) | depth 18 mm | 4 | 12,28,464,560 |  |
| rat_prop | high | obj:recipe_card | rat:chopper | recipe_card / chopper (spine_01) | depth 19 mm | 1 | 636 |  |
| rat_prop | high | obj:towel | rat:cracker_1 | towel / cracker_1 (forearmL) | depth 14 mm | 15 | 0-16,32,40-44,156,616,632,640,648,664,67… |  |
| needle:prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 32 | 350-410,560-620 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (hips) | depth 18 mm | 4 | 4-16 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | depth 16 mm | 10 | 16,316-344,352 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (upper_armL) | depth 18 mm | 2 | 244-248 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (head/spine_01) | depth 18 mm | 3 | 84,112-116 |  |
| poke:rat_prop | high | kitchen | rat:noodle_cook | kitchen_counter / noodle_cook (upper_armL) | depth 13 mm | 18 | 73.4-74,82-95.5 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 27.4-30.5,73.4-95.5 |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (upper_armL) | depth 17 mm | 5 | 172,212,252,576-580 |  |
| rat_prop | high | prop:stand_chef | rat:seasoner | stand_chef_merged_MAT_atlas_2 / seasoner (spine_01) | depth 18 mm | 3 | 412-420 |  |
| rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (thighR/thighR) | depth 18 mm | 1 | 76 |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (shinL) | depth 17 mm | 4 | 336-344,416 |  |
| poke:rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (thighL/spine_01) | depth 18 mm | 1 | 29.5 |  |
| needle:rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (spine_02/ear_01L) | depth 18 mm | 1 | 560 |  |
| prop_prop | high | kitchen | obj:noodle_clump_3 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 18 mm | 1 | 444 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (shinR) | depth 18 mm | 3 | 404-412 |  |
| rat_float | high | rat:scorer | kitchen |  / kitchen_counter | gap 18 mm | 1 | 12 |  |
| rat_prop | high | obj:oil_dish | rat:scallion_cut | oil_dish / scallion_cut (footR) | depth 18 mm | 2 | 376-380 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (spine_01) | depth 14 mm | 13 | 74-75.5,83.5-85,89.4-95.5 |  |
| poke:held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 17 mm | 3 | 76.4-77 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 2 | 32,40 |  |
| poke:held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (ear_01R) | depth 18 mm | 2 | 29.5-30.5 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 1 | 0 |  |
| rat_prop | high | obj:tomato_3 | rat:plater | tom_whole_skin / plater (thighL) | depth 18 mm | 1 | 500 |  |
| needle:rat_rat | high | rat:chef | rat:chopper | chef / chopper (thighR/ear_01L) | depth 13 mm | 15 | 354-410 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged_MAT_atlas_2 / porter_a (thighR) | depth 18 mm | 1 | 360 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (tail_14/spine_01) | depth 18 mm | 1 | 8 |  |
| held_vs_holder | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01L) | depth 18 mm | 1 | 160 |  |
| rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (hips) | depth 17 mm | 2 | 208,244 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (spine_01) | depth 17 mm | 2 | 32,40 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 16 mm | 4 | 0-12 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (upper_armL) | depth 17 mm | 2 | 260-264 |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_counter | gap 17 mm | 1 | 548 |  |
| needle:obj_float | high | obj:plate_egg |  |  | gap 12 mm | 16 | 560-620 |  |
| poke:rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (tail_12/spine_01) | depth 17 mm | 2 | 29.5-30.5 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 17 mm | 1 | 280 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (hips) | depth 17 mm | 1 | 420 |  |
| rat_prop | high | prop:stand_blancher | rat:plater | stand_blancher_body / plater (ear_01R) | depth 16 mm | 3 | 480,540,548 |  |
| rat_prop | high | prop:prop_mug | rat:scorer | prop_mug_merged_MAT_atlas_2 / scorer (hips) | depth 17 mm | 1 | 44 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_a | prop_garlic_merged_FOOD_atlas_6 / porter_a (head) | depth 17 mm | 2 | 376,600 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (thighL/thighR) | depth 17 mm | 2 | 584-588 |  |
| poke:rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (tail_07) | depth 17 mm | 2 | 82,93 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_halved_1_1 / chopper (spine_02) | depth 17 mm | 1 | 316 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (thighR) | depth 16 mm | 2 | 352-356 |  |
| rat_rat | high | rat:scallion_cut | rat:taster | scallion_cut / taster (thighL/ear_01R) | depth 16 mm | 2 | 376,560 |  |
| poke:rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (ear_01L) | depth 16 mm | 2 | 29.5-30.5 |  |
| rat_prop | high | obj:carton | rat:chopper | carton / chopper (upper_armR) | depth 16 mm | 2 | 304-308 |  |
| poke:rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (ear_01R) | depth 16 mm | 2 | 29.5-30.5 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (thighL) | depth 16 mm | 4 | 276-284,292 |  |
| needle:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 32 | 350-410,560-620 |  |
| rat_rat | high | rat:cracker_1 | rat:plater | cracker_1 / plater (thighR/thighR) | depth 16 mm | 1 | 460 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 22 | 96,104-108,120-132,140-148,156,204-212,2… |  |
| poke:rat_prop | high | obj:scallions | rat:porter_a | scal_whole_stalks / porter_a (spine_01) | depth 16 mm | 1 | 30.5 |  |
| poke:rat_sunk | high | rat:blancher | obj:egg_bowl |  / egg_bowl | depth 16 mm | 2 | 76.4-76.5 |  |
| held_vs_holder | high | obj:oil_dish | rat:chef | oil_dish / chef (shoulderL) | depth 16 mm | 1 | 324 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (thighL) | depth 16 mm | 1 | 436 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:blancher | tasting_spoon / blancher (thighL) | depth 16 mm | 1 | 80.5 |  |
| rat_prop | high | obj:recipe_card | rat:blancher | recipe_card / blancher (spine_01) | depth 16 mm | 1 | 664 |  |
| needle:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (neck) | depth 10 mm | 18 | 144,152-200,354,374-378,402 |  |
| poke:rat_sunk | high | rat:blancher | obj:wok |  / prop_wok_merged_MAT_atlas_2 | depth 15 mm | 3 | 84.4-85 |  |
| rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (spine_02/ear_01R) | depth 16 mm | 2 | 552,576 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 13 mm | 10 | 348-352,404,420,432,452,464,476,536-540 |  |
| rat_prop | high | obj:tomato_3 | rat:scorer | tom_quartered_0_1 / scorer (spine_01) | depth 15 mm | 2 | 284,292 |  |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (spine_01) | depth 15 mm | 2 | 288-292 |  |
| rat_sunk | high | rat:scallion_wash | prop:prop_garlic |  / prop_garlic_merged_FOOD_atlas_6 | depth 16 mm | 1 | 604 |  |
| rat_sunk | high | rat:porter_b | prop:stand_blancher |  / stand_blancher_body | depth 16 mm | 1 | 12 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (spine_01/ear_01R) | depth 14 mm | 6 | 83.5-85,89.4,95.5 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 17 | 36,52-56,64,72,88,96-104,120-124,156,164… |  |
| poke:rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (ear_01R) | depth 11 mm | 14 | 29.5-30.5,75.5-77,83.5-84.5,90-94.5 |  |
| rat_prop | high | obj:wok | rat:blancher | prop_wok_merged_MAT_atlas_2 / blancher (spine_01) | depth 15 mm | 1 | 84 |  |
| rat_prop | high | obj:tomato_3 | rat:chopper | tom_quartered_3_1 / chopper (hips) | depth 15 mm | 2 | 312-316 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_board | tom_quartered_1_1 / prop_board_merged_MAT_atlas_2 | depth 15 mm | 1 | 292 |  |
| held_vs_surface | high | obj:bowl_1 | obj:pot | bowl_1 / prop_pot_merged_MAT_atlas_2 | depth 15 mm | 1 | 76 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (neck) | depth 15 mm | 1 | 172 |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (ear_01R) | depth 12 mm | 9 | 156,188,232-236,308,612,640,668,676 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (footR) | depth 14 mm | 4 | 68,124,152,552 |  |
| poke:rat_prop | high | obj:oil_dish | rat:blancher | oil_dish / blancher (shinL) | depth 14 mm | 3 | 81.4-82 |  |
| rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (hips) | depth 15 mm | 1 | 56 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 27 | 100-128,144-164,180-204,220-240 |  |
| rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (upper_armL) | depth 12 mm | 9 | 0,32-36,96,284,376,408,688-692 |  |
| poke:rat_prop | high | obj:egg_3 | rat:blancher | egg_whole / blancher (thighR) | depth 14 mm | 3 | 28,73.4-74 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_counter / spider_basket | depth 12 mm | 10 | 104,124,140-144,164,180-184,204,220-224 |  |
| rat_prop | high | obj:colander | rat:cracker_1 | colander_body / cracker_1 (chest) | depth 14 mm | 1 | 460 |  |
| rat_prop | high | prop:prop_garlic | rat:scallion_wash | prop_garlic_merged_FOOD_atlas_6 / scallion_wash (toeR) | depth 14 mm | 1 | 604 |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (ear_01L) | depth 9 mm | 18 | 4,84,112,144,208,264,292,388,396,404,516… |  |
| rat_prop | high | obj:bowl_1 | rat:blancher | bowl_1 / blancher (ear_01R) | depth 14 mm | 1 | 608 |  |
| poke:rat_prop | high | obj:carton | rat:blancher | carton / blancher (thighR) | depth 14 mm | 3 | 28,73.4-74 |  |
| rat_sunk | high | rat:noodle_cook | prop:stand_noodle_cook |  / stand_noodle_cook_body | depth 14 mm | 1 | 316 |  |
| rat_rat | high | rat:chef | rat:chopper | chef / chopper (thighR/tail_01) | depth 12 mm | 7 | 352,384,392-396,500,532,544 |  |
| needle:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (shinR) | depth 9 mm | 16 | 140-200 |  |
| poke:held_vs_surface | high | obj:carton | obj:egg_2 | carton / egg_whole | depth 14 mm | 1 | 76.4 |  |
| needle:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (spine_01) | depth 9 mm | 15 | 144-200 |  |
| rat_rat | high | rat:cracker_2 | rat:taster | cracker_2 / taster (head/head) | depth 14 mm | 1 | 64 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (head) | depth 14 mm | 1 | 328 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (spine_02) | depth 14 mm | 1 | 336 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 14 mm | 1 | 94.5 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 13 mm | 2 | 64,148 |  |
| needle:held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (thighR) | depth 9 mm | 15 | 144-200 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (hips) | depth 13 mm | 2 | 76-80 |  |
| needle:rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (head) | depth 10 mm | 10 | 354-366,374-382,394,406-410 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (upper_armR/thighL) | depth 13 mm | 3 | 90-94.5 |  |
| rat_prop | high | obj:scallions | rat:scallion_wash | scal_whole_leaves / scallion_wash (spine_01) | depth 13 mm | 1 | 48 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 23 | 0-8,48-52,60,80-84,128,152,160,180,196,2… |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (hips) | depth 11 mm | 6 | 320,328,356,384-388,396 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (chest) | depth 13 mm | 1 | 416 |  |
| needle:held_vs_surface | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 15 | 354-410 |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (tail_07) | depth 12 mm | 5 | 56,452,576,596,608 |  |
| rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (thighL) | depth 13 mm | 2 | 164,344 |  |
| poke:rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (toeL/spine_01) | depth 13 mm | 1 | 28 |  |
| rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged_ICE_cubes / seasoner (thighR) | depth 12 mm | 3 | 168,188-192 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 2 | 588-592 |  |
| rat_prop | high | obj:towel | rat:plater | towel / plater (forearmL) | depth 13 mm | 1 | 412 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (forearmR) | depth 12 mm | 2 | 128-132 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_b_merged_MAT_atlas_2 / porter_b (toeR) | depth 13 mm | 1 | 388 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_b | egg_bowl / porter_b (neck) | depth 12 mm | 2 | 304,316 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (ear_01L) | depth 10 mm | 8 | 80.5-92.4 |  |
| rat_sunk | high | rat:porter_b | prop:stand_porters_group |  / stand_porter_b_merged_MAT_atlas_2 | depth 12 mm | 1 | 388 |  |
| rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_01) | depth 12 mm | 1 | 80 |  |
| poke:rat_prop | high | obj:spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 11 mm | 4 | 30.5,76.5,81.4,91.4 |  |
| needle:rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (thighR) | depth 12 mm | 1 | 350 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (thighR) | depth 12 mm | 1 | 268 |  |
| rat_prop | high | obj:egg_bowl | rat:scallion_cut | egg_bowl / scallion_cut (head) | depth 12 mm | 1 | 320 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (shoulderR) | depth 10 mm | 6 | 32,276,288-292,300,596 |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (tail_01) | depth 10 mm | 6 | 156,288-296,304-308 |  |
| poke:rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (shinR) | depth 9 mm | 9 | 73.4-80.5 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (head) | depth 12 mm | 2 | 328,336 |  |
| needle:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (ear_01L) | depth 10 mm | 7 | 164-184,196 |  |
| needle:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_11) | depth 11 mm | 5 | 156,164,176,188-192 |  |
| rat_prop | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (head) | depth 12 mm | 1 | 176 |  |
| rat_prop | high | obj:tasting_spoon | rat:porter_a | tasting_spoon / porter_a (thighR) | depth 12 mm | 1 | 364 |  |
| prop_prop | high | obj:bowl_1 | obj:bowl_3 | bowl_1 / bowl_3 | depth 12 mm | 1 | 664 |  |
| needle:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (spine_01) | depth 7 mm | 15 | 144-200 |  |
| poke:rat_prop | high | obj:towel | rat:cracker_1 | towel / cracker_1 (forearmL) | depth 11 mm | 2 | 29.5-30.5 |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_counter / blancher (tail_13) | depth 9 mm | 8 | 28-29.5,83.5-93 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 12 mm | 1 | 256 |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (tail_01) | depth 11 mm | 3 | 408,424-428 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (shinR) | depth 7 mm | 15 | 354-410 |  |
| rat_prop | high | obj:recipe_card | rat:peeler_1 | recipe_card / peeler_1 (spine_01) | depth 12 mm | 1 | 612 |  |
| needle:rat_rat | high | rat:scallion_cut | rat:taster | scallion_cut / taster (head/ear_01R) | depth 12 mm | 1 | 560 |  |
| rat_rat | high | rat:porter_a | rat:scallion_wash | porter_a / scallion_wash (neck/forearmR) | depth 11 mm | 4 | 428,460,504,540 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_1 | prop_garlic_merged_FOOD_atlas_6 / peeler_1 (tail_02) | depth 11 mm | 1 | 576 |  |
| poke:rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (tail_05) | depth 11 mm | 1 | 30.5 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (upper_armR) | depth 11 mm | 2 | 108,116 |  |
| rat_prop | high | obj:carton | rat:blancher | carton / blancher (forearmR) | depth 11 mm | 1 | 28 |  |
| rat_prop | high | obj:egg_3 | rat:blancher | egg_whole / blancher (ear_01R) | depth 11 mm | 1 | 28 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (thighL) | depth 11 mm | 1 | 20 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 1 | 284 |  |
| poke:held_vs_surface | high | obj:egg_2 | obj:egg_3 | egg_whole / egg_whole | depth 11 mm | 1 | 76.4 |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_cabinets / scallion_cut (ear_01R) | depth 10 mm | 3 | 368,636,664 |  |
| rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 11 mm | 1 | 88 |  |
| rat_prop | high | obj:dish_greens | rat:porter_a | dish_greens / porter_a (tail_01) | depth 11 mm | 1 | 384 |  |
| held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 11 mm | 1 | 76 |  |
| poke:prop_prop | high | kitchen | obj:egg_1 | kitchen_counter / egg_whole | depth 11 mm | 2 | 29.5-30.5 |  |
| poke:prop_prop | high | kitchen | obj:egg_3 | kitchen_counter / egg_whole | depth 11 mm | 2 | 29.5-30.5 |  |
| rat_prop | high | obj:spider | rat:blancher | spider_basket / blancher (hips) | depth 11 mm | 1 | 244 |  |
| rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (shoulderL/hips) | depth 11 mm | 1 | 272 |  |
| needle:rat_prop | high | obj:spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (hips) | depth 5 mm | 17 | 144-200,366,386 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 11 mm | 1 | 248 |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 11 mm | 1 | 32 |  |
| rat_sunk | high | rat:taster | kitchen |  / kitchen_counter | depth 11 mm | 1 | 328 |  |
| rat_prop | high | prop:prop_candle | rat:plater | candle_wax / plater (head) | depth 11 mm | 1 | 508 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (hips/upper_armR) | depth 10 mm | 1 | 328 |  |
| rat_prop | high | prop:prop_board | rat:porter_b | prop_board_merged_MAT_atlas_2 / porter_b (finger_4_02L) | depth 10 mm | 1 | 548 |  |
| rat_prop | high | obj:wok_spoon | rat:seasoner | spoon / seasoner (hips) | depth 10 mm | 2 | 416,552 |  |
| rat_prop | high | obj:colander | rat:plater | colander_body / plater (shoulderR) | depth 10 mm | 1 | 420 |  |
| poke:held_vs_surface | high | obj:carton | obj:scallions | carton / scal_whole_stalks | depth 10 mm | 1 | 30.5 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_peeling_skin_inner / peeler_1 (head) | depth 10 mm | 2 | 164,172 |  |
| rat_prop | high | obj:wok_eggs | rat:chef | scrambled_egg / chef (spine_02) | depth 10 mm | 1 | 404 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (shinR) | depth 9 mm | 4 | 316,332,340,348 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (thighL) | depth 5 mm | 15 | 354-410 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_14) | depth 10 mm | 1 | 36 |  |
| held_vs_surface | high | obj:knife | obj:tomato_1 | dyn_knife_merged_MAT_atlas_2 / tom_halved_1_1 | depth 10 mm | 1 | 304 |  |
| rat_prop | high | misc:letterboard | rat:peeler_2 | ? / peeler_2 (tail_09) | depth 10 mm | 1 | 576 |  |
| needle:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 16 | 560-620 |  |
| needle:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (toeR) | depth 8 mm | 7 | 180,350,370,390-394,402-406 |  |
| rat_prop | high | misc:posters | rat:porter_a | ? / porter_a (upper_armL) | depth 9 mm | 3 | 276,288,296 |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (neck) | depth 7 mm | 8 | 83.5-85,90-91.4 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 8 mm | 7 | 0-24 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (forearmR) | depth 10 mm | 1 | 596 |  |
| rat_prop | high | prop:prop_mug | rat:scallion_cut | prop_mug_merged_MAT_atlas_2 / scallion_cut (shinR) | depth 10 mm | 1 | 656 |  |
| poke:prop_prop | high | kitchen | obj:egg_4 | kitchen_counter / egg_whole | depth 10 mm | 1 | 29.5 |  |
| rat_prop | high | misc:letterboard | rat:porter_b | ? / porter_b (thighR) | depth 9 mm | 1 | 372 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:peeler_1 | prop_scallion_dishes_merged_MAT_atlas_2 / peeler_1 (thighL) | depth 9 mm | 1 | 580 |  |
| poke:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 12 | 29.5-30.5,75.5-79.5,84.4-84.5,93-95.5 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 9 mm | 2 | 360,380 |  |
| rat_prop | high | misc:posters | rat:plater | ? / plater (ear_01R) | depth 9 mm | 1 | 512 |  |
| held_vs_surface | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_halved_0_1 | depth 9 mm | 2 | 296-300 |  |
| poke:rat_prop | high | prop:stand_chef | rat:blancher | stand_chef_merged_MAT_atlas_2 / blancher (spine_01) | depth 9 mm | 3 | 81.4-82 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (ear_01L) | depth 9 mm | 2 | 308-312 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 7 | 0-24 |  |
| held_vs_holder | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (forearmL) | depth 9 mm | 1 | 604 |  |
| needle:rat_rat | high | rat:plater | rat:taster | plater / taster (spine_02/finger_4_02R) | depth 9 mm | 1 | 564 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footL) | depth 6 mm | 9 | 424,432,440,468,476,500,532,540,608 |  |
| held_vs_surface | high | obj:bowl_1 | obj:dish_greens | bowl_1 / dish_greens | depth 9 mm | 1 | 472 |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_cabinets / spider_basket | depth 8 mm | 4 | 324-328,336-340 |  |
| prop_prop | high | obj:noodles | prop:prop_dish_rack | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_dish_rack_merged_MAT_atlas_2 | depth 9 mm | 2 | 388-392 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_2 | egg_whole / cracker_2 (tail_05) | depth 9 mm | 1 | 64 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_25 / peeler_1 (head) | depth 9 mm | 1 | 248 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (tail_03) | depth 9 mm | 2 | 68,116 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_2 | bowl_3 / peeler_2 (tail_03) | depth 9 mm | 1 | 600 |  |
| needle:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (upper_armR/head) | depth 9 mm | 1 | 184 |  |
| poke:rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (upper_armL) | depth 9 mm | 1 | 29.5 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 7 | 0-24 |  |
| rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (shinR) | depth 9 mm | 1 | 16 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (toeL) | depth 9 mm | 1 | 368 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_a | stand_porter_a_merged_MAT_atlas_2 / porter_a (shinR) | depth 9 mm | 1 | 388 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (shinL) | depth 6 mm | 9 | 248,436-440,448,464,472,492,504,540 |  |
| held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged_MAT_atlas_2 / prop_board_merged_MAT_atlas_2 | depth 9 mm | 1 | 296 |  |
| rat_prop | high | obj:spider | rat:noodle_cook | spider_basket / noodle_cook (ear_01L) | depth 8 mm | 1 | 0 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (upper_armL) | depth 8 mm | 1 | 86.5 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 8 mm | 3 | 78.4-79 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 2 | 28-32 |  |
| poke:held_vs_surface | high | obj:egg_2 | obj:scallions | egg_whole / scal_whole_roots | depth 8 mm | 1 | 30.5 |  |
| held_vs_holder | high | obj:ladle | rat:plater | dyn_ladle_merged_MAT_atlas_2 / plater (head) | depth 7 mm | 3 | 508,516,540 |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (footL) | depth 7 mm | 5 | 32,100,288,296,308 |  |
| held_vs_surface | high | obj:carton | obj:pot | carton / prop_pot_merged_MAT_atlas_2 | depth 8 mm | 1 | 380 |  |
| rat_prop | high | prop:prop_mug | rat:porter_a | prop_mug_merged_MAT_atlas_2 / porter_a (spine_02) | depth 8 mm | 1 | 284 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (tail_01) | depth 8 mm | 1 | 428 |  |
| held_vs_surface | high | obj:carton | obj:ice_bath | carton / prop_ice_bath_merged_MAT_atlas_2 | depth 8 mm | 1 | 36 |  |
| rat_prop | high | obj:sponge | rat:plater | dyn_sponge_merged_MAT_atlas_2 / plater (spine_01) | depth 8 mm | 1 | 452 |  |
| rat_prop | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (head) | depth 6 mm | 5 | 400,420,436,448,468 |  |
| needle:held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 8 mm | 1 | 140 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 8 mm | 1 | 24 |  |
| rat_prop | high | obj:tomato_3 | rat:cracker_1 | tom_scored_skin / cracker_1 (thighL) | depth 8 mm | 1 | 124 |  |
| held_vs_surface | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_FOOD_atlas_6 | depth 8 mm | 1 | 188 |  |
| rat_prop | high | prop:stand_ladle | rat:plater | stand_ladle_body / plater (ear_01L) | depth 7 mm | 2 | 488,516 |  |
| needle:rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (shinR) | depth 7 mm | 2 | 350,390 |  |
| rat_prop | high | prop:stand_chef | rat:scallion_cut | stand_chef_merged_MAT_atlas_2 / scallion_cut (head) | depth 7 mm | 1 | 376 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 7 mm | 1 | 248 |  |
| rat_rat | high | rat:peeler_1 | rat:scallion_cut | peeler_1 / scallion_cut (thighL/thighL) | depth 7 mm | 1 | 572 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_quartered_1_1 | depth 6 mm | 3 | 308-316 |  |
| rat_prop | high | misc:letterboard | rat:noodle_cook | ? / noodle_cook (thighL) | depth 7 mm | 1 | 72 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 1 | 176 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 1 | 216 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (footL) | depth 6 mm | 3 | 68,316,336 |  |
| rat_prop | high | obj:brush | rat:plater | brush / plater (shoulderR) | depth 7 mm | 1 | 468 |  |
| held_vs_surface | high | kitchen | obj:bowl_2 | kitchen_cabinets / bowl_2 | depth 7 mm | 1 | 636 |  |
| prop_prop | high | obj:noodles | obj:wok_spoon | dyn_noodles_cooked_merged_FOOD_atlas_13 / spoon | depth 6 mm | 4 | 440-452 |  |
| poke:rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_13) | depth 6 mm | 2 | 29.5-30.5 |  |
| rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_b_merged_MAT_atlas_2 / noodle_cook (head) | depth 6 mm | 1 | 40 |  |
| rat_prop | high | obj:plate_egg | rat:chef | plate_egg / chef (spine_01) | depth 6 mm | 1 | 404 |  |
| needle:rat_prop | high | obj:sponge | rat:scallion_wash | dyn_sponge_merged_MAT_atlas_2 / scallion_wash (upper_armR) | depth 6 mm | 2 | 144,354 |  |
| rat_prop | high | obj:carton | rat:cracker_1 | carton / cracker_1 (toeR) | depth 6 mm | 1 | 104 |  |
| rat_prop | high | obj:brush | rat:porter_a | brush / porter_a (thighR) | depth 6 mm | 1 | 380 |  |
| rat_prop | high | obj:egg_bowl | rat:seasoner | egg_bowl / seasoner (thighL) | depth 6 mm | 1 | 416 |  |
| rat_prop | high | prop:prop_mug | rat:peeler_2 | prop_mug_merged_MAT_atlas_2 / peeler_2 (spine_02) | depth 6 mm | 1 | 600 |  |
| poke:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 4 | 27.4-30.5 |  |
| rat_prop | high | obj:egg_4 | rat:scorer | egg_cracked / scorer (tail_11) | depth 6 mm | 2 | 288-292 |  |
| rat_prop | high | kitchen | rat:chef | kitchen_cabinets / chef (shinR) | depth 6 mm | 1 | 432 |  |
| poke:rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (head/tail_05) | depth 6 mm | 1 | 77 |  |
| held_vs_holder | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 6 mm | 1 | 432 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 5 | 300-316 |  |
| held_vs_holder | high | obj:plating_spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 5 mm | 2 | 448-452 |  |
| rat_prop | high | obj:compost | rat:blancher | compost_bowl / blancher (spine_01) | depth 6 mm | 1 | 156 |  |
| needle:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 1 | 140 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 3 | 328,336-340 |  |
| rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (tail_10) | depth 6 mm | 1 | 36 |  |
| rat_prop | high | prop:prop_board | rat:plater | prop_board_merged_MAT_atlas_2 / plater (forearmL) | depth 6 mm | 1 | 468 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (spine_02) | depth 6 mm | 1 | 576 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (tail_08) | depth 5 mm | 1 | 0 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 1 | 248 |  |
| prop_prop | high | obj:carton | obj:tomato_1 | carton / tom_halved_0_2 | depth 5 mm | 1 | 304 |  |
| rat_prop | high | obj:skins_2 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (thighL) | depth 5 mm | 1 | 596 |  |
| needle:rat_rat | high | rat:blancher | rat:plater | blancher / plater (upper_armR/tail_05) | depth 5 mm | 1 | 140 |  |
| rat_prop | high | obj:spider | rat:porter_a | dyn_spider_merged_MAT_atlas_2 / porter_a (ear_01L) | depth 5 mm | 2 | 12,28 |  |
| prop_prop | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 1 | 320 |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (shinL/tail_01) | depth 5 mm | 1 | 412 |  |
| rat_prop | high | obj:skins_3 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (thighL) | depth 5 mm | 1 | 596 |  |
| held_vs_surface | high | obj:plating_spider | obj:spider | dyn_spider_merged_MAT_atlas_2 / spider_basket | depth 5 mm | 2 | 132,212 |  |
| poke:held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 1 | 80.5 |  |
| rat_prop | high | obj:compost | rat:noodle_cook | compost_bowl / noodle_cook (tail_08) | depth 5 mm | 1 | 588 |  |
| rat_prop | high | prop:stand_chef | rat:chef | stand_chef_merged_MAT_atlas_2 / chef (tail_02) | depth 4 mm | 2 | 404,412 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (spine_01/tail_06) | depth 5 mm | 1 | 8 |  |
| prop_prop | high | obj:plating_spider | prop:prop_dish_rack | dyn_spider_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 1 | 56 |  |
| held_vs_surface | high | obj:salt | obj:spider | prop_salt_merged_FOOD_atlas_6 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 1 | 188 |  |
| rat_prop | high | prop:stand_porters_group | rat:plater | stand_porter_a_merged_MAT_atlas_2 / plater (thighR) | depth 5 mm | 1 | 464 |  |
| held_vs_surface | high | obj:pot | prop:prop_fruit_bowl | prop_pot_merged_MAT_atlas_2 / prop_fruit_bowl_merged_MAT_atlas_2 | depth 5 mm | 1 | 60 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 1 | 80 |  |
| rat_prop | high | obj:ice_bath | rat:blancher | prop_ice_bath_merged_MAT_atlas_2 / blancher (footR) | depth 5 mm | 1 | 232 |  |
| poke:held_vs_surface | high | kitchen | obj:scallion_knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 5 mm | 1 | 86.5 |  |
| prop_prop | high | kitchen | obj:bowl_3 | kitchen_cabinets / bowl_3 | depth 4 mm | 1 | 664 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_a_merged_MAT_atlas_2 / noodle_cook (upper_armR) | depth 4 mm | 1 | 30.5 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:noodle_cook | prop_fruit_bowl_merged_MAT_atlas_2 / noodle_cook (tail_07) | depth 4 mm | 1 | 64 |  |
| rat_rat | high | rat:plater | rat:scallion_wash | plater / scallion_wash (thighR/shinR) | depth 4 mm | 1 | 452 |  |
| rat_prop | high | prop:prop_garlic | rat:chopper | prop_garlic_merged_FOOD_atlas_6 / chopper (shinL) | depth 4 mm | 1 | 44 |  |
| rat_prop | high | prop:prop_letterboard | rat:noodle_cook | prop_letterboard_merged_MAT_atlas_2 / noodle_cook (thighL) | depth 4 mm | 1 | 72 |  |
| rat_rat | high | rat:scallion_cut | rat:seasoner | scallion_cut / seasoner (ear_01L/upper_armR) | depth 4 mm | 1 | 664 |  |
| needle:rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (tail_04/tail_13) | depth 4 mm | 1 | 580 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (thighL) | depth 4 mm | 1 | 340 |  |
| poke:rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (head) | depth 4 mm | 1 | 92.4 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (footL) | depth 4 mm | 1 | 244 |  |
| rat_prop | high | obj:skins_1 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (thighL) | depth 4 mm | 1 | 596 |  |
| static_prop_prop | high | kitchen | prop:prop_shelf_dressing | kitchen_cabinets / prop_shelf_dressing_merged_FOOD_atlas_ds_8 | depth 18 mm | 3 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_basil | kitchen_wall / prop_basil_merged_FOOD_atlas_ds_8 | depth 12 mm | 2 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_rainwear | kitchen_wall / prop_rainwear_merged_MAT_atlas_2 | depth 12 mm | 1 | 0 |  |
| rat_prop | verify | kitchen | rat:porter_a | kitchen_wall / porter_a (thighR) | depth 16 mm | 26 | 12,36,276,288,296,304,316,324,332,340,35… |  |
| rat_overlap | high | rat:cracker_1 | rat:plater |  | dist 0.0289 m | 1 | 460 |  |
| rat_overlap | high | rat:seasoner | rat:plater |  | dist 0.0376 m | 1 | 508 |  |
| rat_overlap | high | rat:blancher | rat:peeler_1 |  | dist 0.039 m | 1 | 572 |  |
| poke:rat_overlap | high | rat:blancher | rat:porter_a |  | dist 0.0369 m | 1 | 75.5 |  |
| poke:held_vs_surface | verify | kitchen | obj:carton | kitchen_wall / carton | depth 9 mm | 2 | 29.5-30.5 |  |
| zfight_hint | high | kitchen | prop:prop_cookbooks | kitchen_room / prop_cookbooks_merged_MAT_atlas_2 |  | 1 | undefined |  |

## Allowlisted
- prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (95)
- prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (116)
- prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (109)
- needle:prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (48)
- prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (95)
- prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (95)
- prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (32)
- prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (32)
- needle:prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (32)
- prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (109)
- prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (123)
- prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (116)
- held_vs_surface obj:plating_spider / obj:pot: §gate (b): authored hand/tool contact only: tool tip in its vessel (6)
- needle:prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (48)
- needle:prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (48)
- needle:prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- held_vs_holder obj:bowl_1 / rat:scallion_wash: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (109)
- needle:prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (112)
- held_vs_holder obj:bowl_1 / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- held_vs_holder obj:dish_greens / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- poke:held_vs_surface obj:dish_whites / obj:scallions: §gate (b): authored hand/tool contact only: food in its vessel (3)
- needle:prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:held_vs_surface obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (3)
- held_vs_surface obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_holder obj:dish_whites / rat:taster: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (14)
- rat_prop obj:tomato_2 / rat:chopper: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:tomato_2 / rat:peeler_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (4)
- held_vs_holder obj:bowl_3 / rat:porter_b: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:noodles / obj:pot: §gate (b): authored hand/tool contact only: food in its vessel (1)
- prop_prop obj:egg_4 / obj:ice_bath: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_surface obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (2)
- poke:prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (6)
- held_vs_surface obj:pot / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_holder obj:oil_dish / rat:taster: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:noodles / rat:noodle_cook: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (3)
- held_vs_surface obj:dish_whites / obj:scallions: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_holder obj:spider / rat:blancher: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (3)
- prop_prop obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (3)
- prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- rat_prop obj:carton / rat:cracker_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- prop_prop kitchen / obj:egg_1: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (27)
- prop_prop kitchen / obj:egg_2: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (27)
- prop_prop kitchen / obj:egg_3: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (27)
- prop_prop kitchen / obj:egg_4: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (27)
