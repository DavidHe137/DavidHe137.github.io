# QA audit: dir_e4f0ebb_s6

- commit: `e4f0ebb HEAD`, quality=low, every 6 s over 0-640 s, cams default,counter; runtime 302 s
- **FAIL**: 443 open issue groups (rat_prop 157, needle:rat_prop 33, needle:rat_float 1, poke:rat_prop 59, obj_float 3, rat_float 9, poke:rat_sunk 3, rat_sunk 7, poke:obj_float 2, held_vs_surface 33, held_vs_holder 34, needle:held_vs_holder 1, needle:rat_rat 5, rat_rat 33, poke:rat_rat 11, poke:rat_float 2, prop_prop 19, poke:held_vs_surface 9, poke:held_vs_holder 4, poke:prop_prop 3, needle:prop_prop 6, needle:obj_float 1, no_support 1, static_prop_prop 3, rat_overlap 2, poke:rat_overlap 1, zfight_hint 1); 88 allowlisted
- **DONE gate: NOT MET**: 201 episode failures {"visible >= 10 mm":166,"prop inside furniture":20,"float/sunk >= 10 mm":15}, render 0, page errors 0, director warnings 0, pokes not reacting 0 (full list: [gate_failures.md](gate_failures.md))
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=128,320,512, 67 samples through the break (issues tagged scenario); pokes cracker_2x1@68 platerx1@66 scallion_washx1@70 porter_bx1@25 porter_ax1@72 scorerx1@75 cracker_1x4@80
- contact sheets: [default 0-624](sheet_default_01.jpg) · [counter 0-624](sheet_counter_01.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 386 (plus 204 hidden ones ≥ 1 cm, 763 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | needle:rat_float | rat:porter_a | kitchen | 512-572 | 66 / 66 | 45 mm | wide |  / kitchen_counter | [crop](episodes/01_needle-rat_float_rat-porter_a_kitchen_t572.jpg) |
| 2 | poke:rat_sunk | rat:peeler_1 | kitchen | 68.4-73 | 24 / 10.6 | 58 mm | default,wide |  / kitchen_cabinets | [crop](episodes/02_poke-rat_sunk_rat-peeler_1_kitchen_t69.jpg) |
| 3 | needle:held_vs_holder | obj:egg_bowl | rat:chef | 326-380 | 60 / 60 | 28 mm | default,wide | egg_bowl / chef (spine_01) | [crop](episodes/03_needle-held_vs_holder_obj-egg_bowl_rat-chef_t326.jpg) |
| 4 | needle:rat_rat | rat:peeler_2 | rat:scallion_cut | 512-572 | 66 / 66 | 27 mm | default,wide | peeler_2 / scallion_cut (upper_armL/hips) | [crop](episodes/04_needle-rat_rat_rat-peeler_2_rat-scallion_cut_t524.jpg) |
| 5 | poke:rat_prop | obj:bowl_1 | rat:scallion_cut | 73.5-86.5 | 18 / 19 | 50 mm | wide | bowl_1 / scallion_cut (head) | [crop](episodes/05_poke-rat_prop_obj-bowl_1_rat-scallion_cut_t73.5.jpg) |
| 6 | obj_float | obj:scallions |  | 30-42 | 18 / 18 | 46 mm | wide |  | [crop](episodes/06_obj_float_obj-scallions__t42.jpg) |
| 7 | obj_float | obj:plate_egg |  | 402-636 | 240 / 240 | 12 mm | default |  | [crop](episodes/07_obj_float_obj-plate_egg__t636.jpg) |
| 8 | rat_prop | obj:bowl_2 | rat:chopper | 516-570 | 54 / 60 | 24 mm | default,wide | bowl_2 / chopper (thighL) | [crop](episodes/08_rat_prop_obj-bowl_2_rat-chopper_t534.jpg) |
| 9 | prop_prop | obj:bowl_1 | obj:dish_whites | 0-288 | 294 / 294 | 9 mm | wide | bowl_1 / dish_whites |  |
| 10 | needle:rat_rat | rat:scallion_cut | rat:scorer | 512-548 | 42 / 42 | 23 mm | default,wide | scallion_cut / scorer (hips/upper_armL) | [crop](episodes/09_needle-rat_rat_rat-scallion_cut_rat-scorer_t542.jpg) |
| 11 | needle:rat_prop | obj:bowl_2 | rat:seasoner | 512-542 | 30 / 36 | 27 mm | default,wide,counter | bowl_2 / seasoner (ear_01L) | [crop](episodes/10_needle-rat_prop_obj-bowl_2_rat-seasoner_t542.jpg) |
| 12 | needle:rat_rat | rat:cracker_1 | rat:taster | 320-380 | 54 / 66 | 18 mm | default,wide | cracker_1 / taster (spine_01/ear_01R) | [crop](episodes/11_needle-rat_rat_rat-cracker_1_rat-taster_t380.jpg) |
| 13 | needle:rat_prop | obj:oil_dish | rat:cracker_1 | 320-380 | 36 / 66 | 21 mm | default | oil_dish / cracker_1 (thighL) | [crop](episodes/12_needle-rat_prop_obj-oil_dish_rat-cracker_1_t320.jpg) |
| 14 | poke:prop_prop | obj:bowl_1 | obj:dish_whites | 66.4-86.5 | 180 / 26.1 | 9 mm | wide | bowl_1 / dish_whites |  |
| 15 | rat_float | rat:blancher | kitchen | 132-132 | 6 / 6 | 47 mm | default,wide |  / kitchen_cabinets | [crop](episodes/13_rat_float_rat-blancher_kitchen_t132.jpg) |
| 16 | poke:obj_float | obj:scallions |  | 28.5-28.5 | 6 / 6 | 46 mm | wide |  | [crop](episodes/14_poke-obj_float_obj-scallions__t28.5.jpg) |
| 17 | poke:rat_prop | obj:salt | rat:peeler_1 | 68.4-69.5 | 18 / 7.1 | 26 mm | default,wide | prop_salt_merged_MAT_atlas_2 / peeler_1 (hips) | [crop](episodes/15_poke-rat_prop_obj-salt_rat-peeler_1_t69.5.jpg) |
| 18 | poke:rat_prop | kitchen | rat:seasoner | 67-83 | 54 / 22 | 15 mm | default,counter,wide | kitchen_counter / seasoner (forearmL) | [crop](episodes/16_poke-rat_prop_kitchen_rat-seasoner_t69.5.jpg) |
| 19 | rat_sunk | rat:porter_b | prop:stand_porters_group | 24-24 | 6 / 6 | 44 mm | wide |  / stand_porter_a_merged_MAT_atlas_2 | [crop](episodes/17_rat_sunk_rat-porter_b_prop-stand_porters_group_t24.jpg) |
| 20 | poke:rat_float | rat:blancher | kitchen | 84-86.5 | 18 / 8.5 | 25 mm | default |  / kitchen_cabinets | [crop](episodes/18_poke-rat_float_rat-blancher_kitchen_t86.5.jpg) |
| 21 | needle:obj_float | obj:plate_egg |  | 512-572 | 66 / 66 | 12 mm | default |  | [crop](episodes/19_needle-obj_float_obj-plate_egg__t572.jpg) |
| 22 | rat_prop | obj:bowl_1 | rat:scallion_cut | 462-462 | 6 / 6 | 40 mm | default | bowl_1 / scallion_cut (shinL) | [crop](episodes/20_rat_prop_obj-bowl_1_rat-scallion_cut_t462.jpg) |
| 23 | needle:rat_prop | prop:prop_board | rat:cracker_2 | 512-572 | 36 / 66 | 16 mm | default,wide | prop_board_merged_MAT_atlas_2 / cracker_2 (finger_4_02L) | [crop](episodes/21_needle-rat_prop_prop-prop_board_rat-cracker_2_t542.jpg) |
| 24 | needle:rat_prop | obj:ice_bath | rat:peeler_1 | 128-188 | 54 / 66 | 13 mm | default,wide | prop_ice_bath_merged_MAT_atlas_2 / peeler_1 (spine_02) | [crop](episodes/22_needle-rat_prop_obj-ice_bath_rat-peeler_1_t146.jpg) |
| 25 | rat_prop | obj:pot | rat:noodle_cook | 318-354 | 36 / 42 | 16 mm | default | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | [crop](episodes/23_rat_prop_obj-pot_rat-noodle_cook_t354.jpg) |
| 26 | rat_prop | obj:bowl_1 | rat:plater | 420-426 | 12 / 12 | 27 mm | default,counter,wide | bowl_1 / plater (ear_01L) | [crop](episodes/24_rat_prop_obj-bowl_1_rat-plater_t426.jpg) |
| 27 | rat_rat | rat:blancher | rat:chopper | 564-576 | 18 / 18 | 20 mm | default,counter,wide | blancher / chopper (head/chest) | [crop](episodes/25_rat_rat_rat-blancher_rat-chopper_t576.jpg) |
| 28 | rat_sunk | rat:blancher | kitchen | 138-144 | 6 / 12 | 35 mm | default,wide |  / kitchen_cabinets | [crop](episodes/26_rat_sunk_rat-blancher_kitchen_t138.jpg) |
| 29 | poke:rat_prop | misc:letterboard | rat:chopper | 69-77.5 | 72 / 14.5 | 10 mm | default,counter,wide | ? / chopper (ear_01L) | [crop](episodes/27_poke-rat_prop_misc-letterboard_rat-chopper_t73.5.jpg) |
| 30 | rat_prop | obj:wok_spoon | rat:cracker_1 | 426-462 | 30 / 42 | 15 mm | default,counter,wide | spoon / cracker_1 (head) | [crop](episodes/28_rat_prop_obj-wok_spoon_rat-cracker_1_t444.jpg) |
| 31 | rat_float | rat:blancher | kitchen | 84-96 | 12 / 18 | 24 mm | default,wide |  / kitchen_cabinets | [crop](episodes/29_rat_float_rat-blancher_kitchen_t84.jpg) |
| 32 | rat_prop | obj:wok_spoon | rat:peeler_2 | 240-246 | 12 / 12 | 23 mm | default,counter,wide | spoon / peeler_2 (hips) | [crop](episodes/30_rat_prop_obj-wok_spoon_rat-peeler_2_t240.jpg) |
| 33 | rat_prop | obj:bowl_1 | rat:scallion_cut | 516-522 | 12 / 12 | 23 mm | default,wide | bowl_1 / scallion_cut (hips) | [crop](episodes/31_rat_prop_obj-bowl_1_rat-scallion_cut_t516.jpg) |
| 34 | held_vs_holder | obj:bowl_1 | rat:scallion_wash | 534-534 | 6 / 6 | 32 mm | wide | bowl_1 / scallion_wash (upper_armR) | [crop](episodes/32_held_vs_holder_obj-bowl_1_rat-scallion_wash_t534.jpg) |
| 35 | rat_rat | rat:peeler_1 | rat:porter_b | 594-612 | 24 / 24 | 16 mm | wide | peeler_1 / porter_b (hips/upper_armR) | [crop](episodes/33_rat_rat_rat-peeler_1_rat-porter_b_t600.jpg) |
| 36 | poke:rat_rat | rat:cracker_1 | rat:taster | 70.4-71 | 18 / 6.6 | 18 mm | wide | cracker_1 / taster (upper_armR/thighL) | [crop](episodes/34_poke-rat_rat_rat-cracker_1_rat-taster_t71.jpg) |
| 37 | poke:rat_prop | kitchen | rat:porter_a | 66.4-85.5 | 54 / 25.1 | 10 mm | default,counter,wide | kitchen_counter / porter_a (finger_4_02R) | [crop](episodes/35_poke-rat_prop_kitchen_rat-porter_a_t77.5.jpg) |
| 38 | rat_prop | obj:bowl_3 | rat:scallion_cut | 486-486 | 6 / 6 | 31 mm | default | bowl_3 / scallion_cut (ear_01R) | [crop](episodes/36_rat_prop_obj-bowl_3_rat-scallion_cut_t486.jpg) |
| 39 | needle:prop_prop | obj:bowl_1 | obj:dish_whites | 128-188 | 66 / 66 | 9 mm | wide | bowl_1 / dish_whites |  |
| 40 | poke:rat_rat | rat:cracker_1 | rat:cracker_2 | 68.4-74.5 | 12 / 12.1 | 21 mm | default,counter,wide | cracker_1 / cracker_2 (spine_02/head) | [crop](episodes/37_poke-rat_rat_rat-cracker_1_rat-cracker_2_t68.5.jpg) |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (tail_02) | depth 32 mm | 65 | 0,60,72-78,90,102,120-126,138-144,162-17… |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (forearmL) | depth 50 mm | 35 | 0-24,78,96,108-114,132-174,192-198,216-2… |  |
| needle:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (tail_02) | depth 32 mm | 20 | 128-188,320-332,344-350,362-380 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (tail_01) | depth 26 mm | 36 | 18,78-270,462,474 |  |
| needle:rat_float | high | rat:porter_a | kitchen |  / kitchen_counter | gap 45 mm | 11 | 512-572 |  |
| poke:rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (head) | depth 50 mm | 9 | 25.4-26,73.5-86.5 |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 6 | 0-12,30-42 |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 50 mm | 6 | 66,84,96,132,180,210 |  |
| poke:rat_prop | high | kitchen | rat:peeler_1 | kitchen_cabinets / peeler_1 (ear_01L) | depth 32 mm | 10 | 66.4-76 |  |
| poke:rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (ear_01L) | depth 49 mm | 6 | 25.4-26,73.5-78.5,86.5 |  |
| poke:rat_sunk | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | depth 58 mm | 5 | 68.4-73 |  |
| poke:rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (ear_01L) | depth 42 mm | 4 | 73.5-78.5,86.5 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (ear_01R) | depth 31 mm | 12 | 78,90,132,150-156,174,222,252-258,486,61… |  |
| rat_sunk | high | rat:porter_b | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 44 mm | 2 | 24,390 |  |
| rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 60 mm | 2 | 138-144 |  |
| rat_sunk | high | rat:porter_a | obj:wok |  / prop_wok_merged_MAT_atlas_2 | depth 52 mm | 2 | 312,360 |  |
| rat_sunk | high | rat:scorer | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 6 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_1 | bowl_2 / peeler_1 (hips) | depth 35 mm | 1 | 528 |  |
| rat_sunk | high | rat:chopper | prop:prop_fruit_bowl |  / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 35 mm | 1 | 588 |  |
| poke:rat_sunk | high | rat:scallion_cut | obj:bowl_1 |  | depth 45 mm | 1 | 73.5 |  |
| poke:obj_float | high | obj:scallions |  |  | gap 46 mm | 1 | 28.5 |  |
| poke:obj_float | high | obj:tomato_1 |  |  | gap 28 mm | 15 | 75.4-86.5 |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 22 mm | 32 | 306-318,330-372,384-456,468-510 |  |
| held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 32 mm | 1 | 372 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (upper_armR) | depth 32 mm | 1 | 534 |  |
| needle:held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_01) | depth 28 mm | 10 | 326-380 |  |
| poke:rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (tail_02) | depth 26 mm | 16 | 74.5-86.5 |  |
| rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (head) | depth 23 mm | 24 | 0-24,78,90-96,108-114,132,144-156,174,19… |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (ear_01R) | depth 31 mm | 1 | 540 |  |
| needle:rat_rat | high | rat:peeler_2 | rat:scallion_cut | peeler_2 / scallion_cut (upper_armL/hips) | depth 27 mm | 11 | 512-572 |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 23 mm | 21 | 84-90,102-108,120-138,162-168,180-186,19… |  |
| poke:rat_prop | high | prop:prop_mug | rat:chopper | prop_mug_merged_MAT_atlas_2 / chopper (hips) | depth 29 mm | 3 | 81.4-82.4 |  |
| rat_prop | high | prop:prop_jars | rat:noodle_cook | prop_jars_merged_FOOD_atlas / noodle_cook (tail_04) | depth 30 mm | 1 | 30 |  |
| obj_float | high | obj:tomato_1 |  |  | gap 28 mm | 3 | 78-90 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:seasoner | bowl_2 / seasoner (ear_01L) | depth 27 mm | 5 | 512-524,536-542 |  |
| rat_prop | high | obj:dish_whites | rat:porter_a | dish_whites / porter_a (hips) | depth 28 mm | 1 | 276 |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_counter / blancher (forearmR) | depth 20 mm | 23 | 25.4,66.4-83 |  |
| needle:rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (hips) | depth 21 mm | 19 | 320,338-356,368-380,512-572 |  |
| rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (thighL) | depth 24 mm | 10 | 516-570 |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (thighL) | depth 16 mm | 35 | 12,24,48,60,78-84,102,120-126,150,162-16… |  |
| poke:rat_prop | high | obj:salt | rat:peeler_1 | prop_salt_merged_MAT_atlas_2 / peeler_1 (hips) | depth 26 mm | 4 | 68.4-69.5 |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (spine_01/head) | depth 25 mm | 9 | 6-12,288,348,594-600,618-630 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (ear_01L) | depth 27 mm | 3 | 420-426,498 |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (shinL) | depth 26 mm | 3 | 324-330,402 |  |
| poke:rat_sunk | high | rat:blancher | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 27 mm | 1 | 26 |  |
| rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (upper_armL) | depth 21 mm | 18 | 18-24,36,48,78,132,168-180,222,300-306,3… |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:chopper | prop_fruit_bowl_merged_FOOD_atlas_16 / chopper (spine_01) | depth 26 mm | 1 | 588 |  |
| poke:rat_rat | high | rat:chopper | rat:cracker_1 | chopper / cracker_1 (upper_armL/hips) | depth 26 mm | 2 | 78.5-84 |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (forearmL) | depth 19 mm | 23 | 12-24,36,60,210,258,288-294,324,348-354,… |  |
| needle:rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (tail_01) | depth 23 mm | 10 | 128-176,188 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 16 mm | 29 | 25.4-28.5,67-86.5 |  |
| rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (handR) | depth 12 mm | 42 | 0,18,72-78,234-252,276-288,306-312,330-3… |  |
| poke:rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 25 mm | 3 | 84-86.5 |  |
| rat_prop | high | obj:colander | rat:cracker_1 | colander_body / cracker_1 (spine_01) | depth 24 mm | 5 | 420-444 |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 25 mm | 2 | 480,498 |  |
| prop_prop | high | obj:bowl_1 | obj:dish_whites | bowl_1 / dish_whites | depth 9 mm | 49 | 0-288 |  |
| obj_float | high | obj:plate_egg |  |  | gap 12 mm | 40 | 402-636 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (head/spine_01) | depth 25 mm | 2 | 78,96 |  |
| needle:rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (hips/upper_armL) | depth 23 mm | 7 | 512-548 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 52 | 330-636 |  |
| held_vs_holder | high | obj:oil_dish | rat:chef | oil_dish / chef (ear_01L) | depth 25 mm | 1 | 306 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:cracker_2 | tom_scored_skin / cracker_2 (hips) | depth 24 mm | 3 | 83-84 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 2 | 132-138 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 23 mm | 5 | 156,198-204,240-246 |  |
| needle:rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (thighL) | depth 21 mm | 11 | 320-380 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 1 | 6 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 228 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 1 | 6 |  |
| poke:held_vs_surface | high | obj:tomato_2 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 24 mm | 2 | 81-81.4 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 1 | 162 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (finger_4_02L) | depth 24 mm | 1 | 354 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 16 mm | 24 | 54-60,72-90,102-126,138-150,168-180,198-… |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 107 | 0-636 |  |
| rat_prop | high | obj:colander | rat:peeler_1 | prop_colander_merged_MAT_atlas_2 / peeler_1 (hips) | depth 24 mm | 2 | 408,450 |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter / peeler_1 (upper_armL) | depth 18 mm | 20 | 18,66,102,144,168,180,198,222,240-246,26… |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_scored_skin / peeler_2 (tail_08) | depth 24 mm | 1 | 76 |  |
| rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (thighL) | depth 15 mm | 27 | 18,42-48,72-78,90-96,120-132,150-162,180… |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 174 |  |
| rat_prop | high | obj:oil_dish | rat:scallion_cut | oil_dish / scallion_cut (shinR) | depth 23 mm | 2 | 360-366 |  |
| prop_prop | high | obj:dish_greens | prop:prop_mug | dish_greens / prop_mug_merged_MAT_atlas_2 | depth 23 mm | 2 | 486-492 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_03) | depth 23 mm | 2 | 77.5-78.5 |  |
| poke:rat_prop | high | obj:egg_3 | rat:chopper | egg_whole / chopper (hips) | depth 24 mm | 1 | 84 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (spine_01) | depth 23 mm | 3 | 306,324-330 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 23 mm | 1 | 0 |  |
| poke:held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 21 mm | 7 | 81.4-85.5 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (ear_01R) | depth 23 mm | 1 | 144 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_b_merged_MAT_atlas_2 / noodle_cook (hips) | depth 23 mm | 1 | 28.5 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (spine_02/head) | depth 21 mm | 5 | 68.4-74.5 |  |
| rat_rat | high | rat:cracker_1 | rat:plater | cracker_1 / plater (head/spine_02) | depth 22 mm | 1 | 516 |  |
| held_vs_surface | high | obj:dish_whites | obj:egg_bowl | dish_whites / egg_bowl | depth 22 mm | 1 | 366 |  |
| rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (head/chest) | depth 20 mm | 6 | 42,528-534,564-576 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (thighL) | depth 21 mm | 3 | 318-324,396 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_whole_skin / tom_whole_skin | depth 22 mm | 2 | 0,300 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (footL) | depth 22 mm | 1 | 78 |  |
| held_vs_surface | high | kitchen | obj:egg_2 | kitchen_counter / egg_whole | depth 22 mm | 1 | 66 |  |
| poke:held_vs_surface | high | kitchen | obj:egg_2 | kitchen_counter / egg_whole | depth 22 mm | 1 | 66.4 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 1 | 0 |  |
| held_vs_surface | high | kitchen | obj:egg_3 | kitchen_counter / egg_whole | depth 22 mm | 1 | 90 |  |
| rat_float | high | rat:chef | kitchen |  / kitchen_counter | gap 22 mm | 1 | 396 |  |
| rat_rat | high | rat:cracker_2 | rat:porter_b | cracker_2 / porter_b (ear_01L/spine_01) | depth 21 mm | 2 | 264,588 |  |
| rat_prop | high | obj:plating_spider | rat:plater | spider_basket / plater (tail_01) | depth 21 mm | 1 | 426 |  |
| poke:rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (spine_02/hips) | depth 21 mm | 1 | 77.5 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (shinR) | depth 21 mm | 2 | 390-396 |  |
| rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (shoulderR/upper_armR) | depth 21 mm | 2 | 396-402 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | depth 19 mm | 7 | 318-354 |  |
| rat_prop | high | prop:stand_ladle | rat:plater | stand_ladle_body / plater (forearmL) | depth 21 mm | 1 | 492 |  |
| needle:rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (forearmL) | depth 18 mm | 11 | 512-572 |  |
| needle:rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (spine_01/ear_01R) | depth 18 mm | 9 | 320,332-344,356-380 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (tail_03) | depth 21 mm | 1 | 102 |  |
| held_vs_holder | high | obj:colander | rat:plater | colander_body / plater (head) | depth 20 mm | 2 | 408,450 |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_counter | gap 20 mm | 1 | 30 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (spine_02/upper_armL) | depth 19 mm | 6 | 126,312-324,408-414 |  |
| rat_rat | high | rat:peeler_1 | rat:scorer | peeler_1 / scorer (hips/tail_01) | depth 20 mm | 1 | 54 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 1 | 84 |  |
| rat_prop | high | obj:tomato_3 | rat:chopper | tom_peeled_flesh / chopper (head) | depth 20 mm | 2 | 270,300 |  |
| poke:prop_prop | high | obj:bowl_1 | obj:dish_whites | bowl_1 / dish_whites | depth 9 mm | 34 | 25.4-28.5,66.4-86.5 |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (tail_02) | depth 17 mm | 11 | 18,96,120,156,174,336,384-390,492,534,60… |  |
| rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (upper_armL) | depth 20 mm | 2 | 432-438 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_ICE_cubes / peeler_1 (spine_01) | depth 19 mm | 3 | 132,180,222 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (forearmR) | depth 19 mm | 5 | 6-12,264-276 |  |
| held_vs_surface | high | obj:dish_whites | obj:oil_dish | dish_whites / oil_dish | depth 20 mm | 1 | 366 |  |
| poke:rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (hips/ear_01L) | depth 19 mm | 2 | 26-27.5 |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (handR) | depth 16 mm | 13 | 18-24,144,174,222,240,324-330,408,456,49… |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 45 | 0-24,402-636 |  |
| poke:rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 19 mm | 4 | 68.4-69.5 |  |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (spine_02) | depth 19 mm | 2 | 276-282 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (hips) | depth 18 mm | 4 | 6,18,270,300 |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (ear_01R/spine_02) | depth 18 mm | 3 | 108-114,516 |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (finger_4_02L) | depth 14 mm | 15 | 12,102,180,198-204,234,264,282,312,378-3… |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (forearmL) | depth 15 mm | 12 | 25.4-27.5,67-76,83 |  |
| rat_prop | high | obj:noodles | rat:peeler_1 | dyn_noodles_cooked_merged_FOOD_atlas_18 / peeler_1 (spine_01) | depth 19 mm | 1 | 408 |  |
| rat_prop | high | obj:bowl_3 | rat:blancher | bowl_3 / blancher (ear_01L) | depth 19 mm | 1 | 612 |  |
| rat_float | high | rat:peeler_1 | kitchen |  / kitchen_counter | gap 19 mm | 1 | 60 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 25.4-28.5,66.4-86.5 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (upper_armR/thighL) | depth 18 mm | 3 | 70.4-71 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_board | tom_whole_skin / prop_board_merged_MAT_atlas_2 | depth 19 mm | 1 | 6 |  |
| rat_prop | high | obj:pot | rat:cracker_1 | prop_pot_merged_MAT_atlas_2 / cracker_1 (hips) | depth 19 mm | 1 | 48 |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (upper_armL) | depth 13 mm | 18 | 42,66,78,96-102,162,186-192,228-234,312,… |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 33 | 128-188,320-380,512-572 |  |
| needle:rat_prop | high | prop:prop_jars | rat:porter_b | prop_jars_merged_FOOD_atlas / porter_b (tail_14) | depth 18 mm | 3 | 536-542,554 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_whole_skin / prop_board_merged_MAT_atlas_2 | depth 18 mm | 1 | 6 |  |
| rat_prop | high | prop:prop_mug | rat:porter_b | prop_mug_merged_MAT_atlas_2 / porter_b (thighR) | depth 18 mm | 1 | 270 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (spine_02/head) | depth 18 mm | 1 | 558 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (forearmL) | depth 16 mm | 8 | 168,222,270,342,366,468,510,570 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (thighL/tail_01) | depth 17 mm | 3 | 360-366,396 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_b_merged_MAT_atlas_2 / porter_b (forearmR) | depth 14 mm | 14 | 24,54,198,390,414-432,462-468,486-504 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 1 | 0 |  |
| rat_rat | high | rat:scallion_cut | rat:scallion_wash | scallion_cut / scallion_wash (spine_01/head) | depth 18 mm | 1 | 42 |  |
| rat_prop | high | prop:prop_dish_rack | rat:noodle_cook | prop_dish_rack_merged_MAT_atlas_2 / noodle_cook (spine_01) | depth 18 mm | 1 | 6 |  |
| rat_prop | high | prop:prop_jars | rat:porter_b | prop_jars_merged_FOOD_atlas / porter_b (tail_14) | depth 18 mm | 1 | 390 |  |
| held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged_MAT_atlas_2 / prop_board_merged_MAT_atlas_2 | depth 17 mm | 2 | 24,270 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 1 | 18 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (spine_02/tail_03) | depth 18 mm | 1 | 24 |  |
| held_vs_holder | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01R) | depth 18 mm | 1 | 138 |  |
| rat_rat | high | rat:chef | rat:chopper | chef / chopper (handR/spine_02) | depth 16 mm | 6 | 348,384,426-432,474,486 |  |
| needle:rat_prop | high | prop:stand_blancher | rat:plater | stand_blancher_body / plater (tail_14) | depth 17 mm | 3 | 134-140,326 |  |
| rat_prop | high | obj:egg_3 | rat:peeler_2 | egg_whole / peeler_2 (thighL) | depth 17 mm | 1 | 78 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged_MAT_atlas_2 / porter_a (spine_02) | depth 17 mm | 2 | 312,360 |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (head/chest) | depth 17 mm | 1 | 552 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 11 mm | 20 | 0-6,18,42,66,90-96,126-132,144,546-558,5… |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (spine_02) | depth 16 mm | 3 | 336-342,390 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (ear_01L) | depth 16 mm | 4 | 25.4-28.5 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 16 mm | 3 | 0-12 |  |
| poke:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 24 | 68.4-86.5 |  |
| rat_rat | high | rat:blancher | rat:plater | blancher / plater (tail_07/thighL) | depth 17 mm | 1 | 204 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 15 mm | 6 | 426-432,444,456-462,504 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (hips/upper_armR) | depth 16 mm | 5 | 594-612,630 |  |
| poke:rat_prop | high | obj:scallions | rat:scallion_wash | scal_whole_leaves / scallion_wash (spine_01) | depth 17 mm | 1 | 28.5 |  |
| poke:rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (handR) | depth 12 mm | 16 | 69-80.4 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (thighR) | depth 14 mm | 8 | 306,342,354-384 |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (forearmL) | depth 17 mm | 1 | 366 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (head) | depth 16 mm | 2 | 318-324 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (ear_01R) | depth 16 mm | 1 | 18 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (ear_01L) | depth 16 mm | 1 | 18 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 14 mm | 9 | 128-140,158-188 |  |
| needle:rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_MAT_atlas_2 / peeler_1 (spine_02) | depth 13 mm | 10 | 128-176,188 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 22 | 72,84-96,114-132,150-156,168-186,198-204… |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (finger_1_02R) | depth 11 mm | 16 | 42,60,84-96,108-114,150,354,420-426,450,… |  |
| held_vs_surface | high | obj:carton | obj:wok | carton / prop_wok_merged_MAT_atlas_2 | depth 16 mm | 1 | 18 |  |
| rat_prop | high | obj:compost | rat:porter_b | compost_bowl / porter_b (spine_02) | depth 16 mm | 1 | 378 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (spine_02) | depth 16 mm | 1 | 390 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (head) | depth 15 mm | 2 | 12,30 |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (head) | depth 14 mm | 5 | 306,324-330,372,384 |  |
| needle:obj_float | high | obj:plate_egg |  |  | gap 12 mm | 11 | 512-572 |  |
| poke:rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (shinR) | depth 16 mm | 1 | 69.5 |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (finger_4_01R) | depth 14 mm | 6 | 216,258-264,564,630-636 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (spine_02) | depth 15 mm | 1 | 108 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_3 | recipe_card / tom_scored_skin | depth 15 mm | 1 | 108 |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_cabinets / chopper (thighR) | depth 12 mm | 12 | 12,96,138,168,246,294,324,378,462,540-54… |  |
| rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (thighR/thighR) | depth 15 mm | 1 | 48 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (spine_01) | depth 15 mm | 1 | 372 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:blancher | tom_scored_skin / blancher (ear_01R) | depth 15 mm | 1 | 83.4 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (spine_01) | depth 15 mm | 3 | 306-312,324 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (neck) | depth 15 mm | 1 | 150 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_a_merged_MAT_atlas_2 / porter_b (chest) | depth 15 mm | 1 | 26 |  |
| poke:held_vs_surface | high | obj:tomato_2 | prop:stand_reader | tom_scored_skin / stand_reader_merged_MAT_atlas_2 | depth 15 mm | 1 | 85.5 |  |
| poke:rat_prop | high | obj:egg_2 | rat:peeler_2 | egg_cracked / peeler_2 (tail_05) | depth 15 mm | 1 | 77.5 |  |
| poke:rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (finger_3_02R) | depth 12 mm | 9 | 26,67-71 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (ear_01R/thighL) | depth 15 mm | 2 | 36,282 |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (toeR) | depth 11 mm | 14 | 73.5-85.5 |  |
| needle:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (spine_01) | depth 12 mm | 9 | 134-140,152-188 |  |
| poke:rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (finger_3_02R) | depth 11 mm | 11 | 70.4-82.4 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (tail_11) | depth 15 mm | 1 | 66 |  |
| rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (hips) | depth 15 mm | 1 | 192 |  |
| rat_sunk | high | rat:scallion_cut | kitchen |  / kitchen_counter | depth 14 mm | 1 | 42 |  |
| rat_rat | high | rat:chopper | rat:taster | chopper / taster (thighR/thighL) | depth 14 mm | 1 | 90 |  |
| poke:rat_prop | high | obj:brush | rat:scorer | brush / scorer (thighR) | depth 14 mm | 2 | 26-27.5 |  |
| rat_rat | high | rat:noodle_cook | rat:plater | noodle_cook / plater (ear_01R/head) | depth 14 mm | 1 | 0 |  |
| rat_prop | high | obj:carton | rat:peeler_2 | carton / peeler_2 (thighL) | depth 14 mm | 1 | 78 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_peeled_flesh / peeler_1 (ear_01R) | depth 14 mm | 1 | 198 |  |
| rat_prop | high | obj:bowl_2 | rat:blancher | bowl_2 / blancher (head) | depth 14 mm | 1 | 528 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeling_skin / peeler_2 (upper_armL) | depth 14 mm | 1 | 150 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (spine_02) | depth 14 mm | 1 | 204 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (head) | depth 14 mm | 1 | 338 |  |
| rat_prop | high | obj:noodles | rat:cracker_1 | dyn_noodles_cooked_merged_FOOD_atlas_18 / cracker_1 (tail_01) | depth 13 mm | 3 | 426-438 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 14 mm | 2 | 42-48 |  |
| rat_prop | high | prop:prop_oil | rat:scorer | prop_oil_merged_MAT_atlas_2 / scorer (spine_01) | depth 14 mm | 1 | 114 |  |
| rat_float | high | rat:blancher | prop:prop_fruit_bowl |  / prop_fruit_bowl_merged_FOOD_atlas_16 | gap 14 mm | 1 | 624 |  |
| poke:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (finger_4_02R) | depth 10 mm | 12 | 25.4-27.5,68.5-71,78.5-81 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (thighR) | depth 11 mm | 9 | 408-432,450,474,498-504 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_quartered_3_1 / chopper (head) | depth 14 mm | 1 | 306 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 14 mm | 1 | 366 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_b | prop_garlic_merged_FOOD_atlas_6 / porter_b (toeL) | depth 14 mm | 1 | 582 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (handR) | depth 10 mm | 12 | 69-77.5 |  |
| held_vs_surface | high | obj:plating_spider | obj:spider | dyn_spider_merged_MAT_atlas_2 / spider_basket | depth 14 mm | 1 | 198 |  |
| needle:rat_rat | high | rat:chef | rat:chopper | chef / chopper (footR/spine_01) | depth 12 mm | 5 | 350-356,368-380 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 9 mm | 13 | 66.4,73.5-83.4 |  |
| rat_float | high | rat:peeler_2 | kitchen |  / kitchen_counter | gap 13 mm | 1 | 168 |  |
| rat_prop | high | obj:dish_greens | rat:porter_a | dish_greens / porter_a (footL) | depth 13 mm | 1 | 384 |  |
| needle:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 22 | 320-380,512-572 |  |
| rat_sunk | high | rat:porter_b | prop:prop_mug |  / prop_mug_merged_MAT_atlas_2 | depth 13 mm | 1 | 270 |  |
| rat_prop | high | prop:prop_garlic | rat:plater | prop_garlic_merged_FOOD_atlas_6 / plater (forearmR) | depth 13 mm | 1 | 402 |  |
| rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (head/head) | depth 13 mm | 1 | 36 |  |
| needle:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (chest) | depth 10 mm | 9 | 134-140,152-164,176-188,326 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (finger_4_02R) | depth 10 mm | 9 | 66.4-85.5 |  |
| held_vs_surface | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_whole_skin | depth 13 mm | 1 | 42 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (chest) | depth 13 mm | 1 | 408 |  |
| rat_prop | high | obj:towel | rat:cracker_1 | towel / cracker_1 (head) | depth 11 mm | 6 | 0-12,24,186,552 |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (handL) | depth 12 mm | 3 | 42,306,354 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 2 | 540-546 |  |
| rat_prop | high | obj:egg_3 | rat:chopper | egg_whole / chopper (shinR) | depth 13 mm | 1 | 84 |  |
| held_vs_surface | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 13 mm | 1 | 270 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_FOOD_atlas_16 / porter_b (tail_01) | depth 13 mm | 1 | 384 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 13 mm | 1 | 198 |  |
| rat_rat | high | rat:chopper | rat:porter_a | chopper / porter_a (chest/tail_03) | depth 13 mm | 1 | 546 |  |
| needle:prop_prop | high | obj:bowl_1 | obj:dish_whites | bowl_1 / dish_whites | depth 9 mm | 11 | 128-188 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (spine_02) | depth 13 mm | 1 | 252 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_counter / spider_basket | depth 12 mm | 3 | 132,162,186 |  |
| rat_float | high | rat:scallion_cut | kitchen |  / kitchen_counter | gap 12 mm | 1 | 300 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (tail_14/head) | depth 12 mm | 1 | 26 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:peeler_2 | cracker_1 / peeler_2 (shinR/spine_01) | depth 12 mm | 1 | 27.5 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 20 | 0,24-30,48,60-66,78-84,126,180-186,204-2… |  |
| rat_float | high | rat:chopper | kitchen |  / kitchen_cabinets | gap 12 mm | 1 | 114 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (head) | depth 12 mm | 1 | 288 |  |
| rat_float | high | rat:porter_a | kitchen |  / kitchen_counter | gap 12 mm | 1 | 294 |  |
| rat_prop | high | prop:prop_board | rat:scallion_cut | prop_board_merged_MAT_atlas_2 / scallion_cut (footR) | depth 12 mm | 1 | 618 |  |
| poke:rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 12 mm | 1 | 70.5 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (head/handR) | depth 12 mm | 2 | 342-348 |  |
| rat_rat | high | rat:porter_a | rat:scallion_wash | porter_a / scallion_wash (spine_01/finger_3_02R) | depth 12 mm | 2 | 408,420 |  |
| needle:prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 11 | 512-572 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (shoulderR) | depth 11 mm | 4 | 276-288,552 |  |
| needle:rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (forearmL) | depth 11 mm | 3 | 146-158 |  |
| poke:rat_prop | high | obj:towel | rat:cracker_1 | towel / cracker_1 (upper_armR) | depth 12 mm | 2 | 25.4-26 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (tail_08) | depth 8 mm | 14 | 0,564-636 |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (upper_armR) | depth 12 mm | 1 | 30 |  |
| rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (head/tail_08) | depth 12 mm | 1 | 54 |  |
| poke:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (head) | depth 8 mm | 12 | 68.4-86.5 |  |
| held_vs_holder | high | obj:compost | rat:porter_a | compost_bowl / porter_a (head) | depth 11 mm | 2 | 552-558 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:scallion_wash | prop_fruit_bowl_merged_FOOD_atlas_16 / scallion_wash (head) | depth 12 mm | 1 | 558 |  |
| rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (forearmR) | depth 11 mm | 2 | 138,468 |  |
| poke:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (finger_3_02R) | depth 10 mm | 5 | 69-76 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (shoulderR) | depth 11 mm | 1 | 96 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (ear_01R) | depth 10 mm | 5 | 36,54,66-72,594 |  |
| poke:held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 11 mm | 2 | 25.4-26 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (forearmL) | depth 9 mm | 9 | 150,324,426,444,456-462,564,588,636 |  |
| rat_prop | high | prop:stand_chef | rat:chef | stand_chef_merged_MAT_atlas_2 / chef (hips) | depth 11 mm | 2 | 390-396 |  |
| rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_b_merged_MAT_atlas_2 / blancher (tail_14) | depth 11 mm | 1 | 6 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 11 mm | 1 | 24 |  |
| needle:rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (head) | depth 11 mm | 3 | 320,338,362 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 11 mm | 1 | 120 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 11 mm | 1 | 270 |  |
| poke:rat_prop | high | kitchen | rat:scorer | kitchen_cabinets / scorer (ear_01L) | depth 10 mm | 3 | 84-86.5 |  |
| poke:rat_prop | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (ear_01R) | depth 11 mm | 2 | 69.5-70.4 |  |
| rat_prop | high | prop:prop_garlic | rat:chopper | prop_garlic_merged_FOOD_atlas_6 / chopper (thighL) | depth 11 mm | 1 | 42 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (tail_03) | depth 11 mm | 1 | 54 |  |
| rat_prop | high | obj:egg_bowl | rat:chopper | egg_bowl / chopper (hips) | depth 11 mm | 1 | 306 |  |
| prop_prop | high | kitchen | obj:noodle_clump_3 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 11 mm | 1 | 432 |  |
| poke:rat_prop | high | obj:carton | rat:cracker_1 | carton / cracker_1 (thighR) | depth 9 mm | 6 | 80.4-83.4 |  |
| rat_prop | high | obj:tomato_3 | rat:scorer | tom_peeled_flesh / scorer (ear_01L) | depth 11 mm | 1 | 270 |  |
| needle:rat_prop | high | obj:brush | rat:cracker_2 | brush / cracker_2 (toeL) | depth 9 mm | 5 | 512-518,560-572 |  |
| rat_prop | high | obj:plate_egg | rat:chef | plate_egg / chef (spine_01) | depth 11 mm | 1 | 390 |  |
| held_vs_surface | high | obj:compost | prop:prop_garlic | compost_contents / prop_garlic_merged_FOOD_atlas_6 | depth 11 mm | 1 | 552 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 1 | 282 |  |
| poke:rat_rat | high | rat:blancher | rat:cracker_1 | blancher / cracker_1 (tail_14/thighL) | depth 10 mm | 2 | 25.4-26 |  |
| held_vs_surface | high | obj:bowl_2 | prop:prop_fruit_bowl | bowl_2 / prop_fruit_bowl_merged_MAT_atlas_2 | depth 10 mm | 1 | 588 |  |
| poke:held_vs_surface | high | obj:recipe_card | obj:tomato_2 | recipe_card / tom_scored_skin | depth 10 mm | 2 | 85.5-86.5 |  |
| rat_rat | high | rat:chopper | rat:cracker_1 | chopper / cracker_1 (head/thighR) | depth 10 mm | 1 | 84 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_14) | depth 10 mm | 1 | 36 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (shinR) | depth 10 mm | 2 | 320,350 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (head) | depth 10 mm | 1 | 48 |  |
| rat_prop | high | obj:oil_dish | rat:blancher | oil_dish / blancher (thighL) | depth 10 mm | 1 | 54 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (thighR) | depth 10 mm | 1 | 420 |  |
| rat_prop | high | obj:egg_bowl | rat:scallion_cut | egg_bowl / scallion_cut (head) | depth 10 mm | 2 | 312,366 |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_counter / dyn_spider_merged_MAT_atlas_2 | depth 9 mm | 4 | 324-336,438 |  |
| poke:rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (head/head) | depth 9 mm | 2 | 27.5,81.4 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (forearmL) | depth 7 mm | 8 | 348,384-396,444,474,492-498 |  |
| poke:rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (finger_4_02L) | depth 10 mm | 1 | 26 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:cracker_1 | tom_scored_skin / cracker_1 (thighL) | depth 10 mm | 1 | 75.4 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (shinL) | depth 9 mm | 2 | 168,540 |  |
| poke:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (head) | depth 8 mm | 5 | 67-69.5 |  |
| needle:rat_prop | high | obj:tomato_2 | rat:noodle_cook | tom_whole_skin / noodle_cook (tail_14) | depth 9 mm | 2 | 566-572 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (thighR) | depth 8 mm | 4 | 312-318,330-336 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (footR/head) | depth 9 mm | 1 | 354 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:peeler_2 | egg_bowl / peeler_2 (thighL) | depth 9 mm | 1 | 77.5 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 12 | 102,114-120,132,144,162-174,186-192,204-… |  |
| poke:rat_rat | high | rat:cracker_2 | rat:scorer | cracker_2 / scorer (hips/thighL) | depth 9 mm | 3 | 77.5-80.4 |  |
| held_vs_surface | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_scored_skin | depth 9 mm | 1 | 114 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (thighR) | depth 9 mm | 1 | 246 |  |
| poke:held_vs_surface | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_scored_skin | depth 8 mm | 4 | 70.4-74.5 |  |
| rat_prop | high | prop:stand_porters_group | rat:peeler_1 | stand_porter_a_merged_MAT_atlas_2 / peeler_1 (head) | depth 9 mm | 2 | 540-546 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (upper_armL) | depth 9 mm | 1 | 146 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_a | prop_garlic_merged_FOOD_atlas_6 / porter_a (tail_02) | depth 9 mm | 1 | 282 |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged_MAT_atlas_2 / porter_a (upper_armL) | depth 9 mm | 1 | 558 |  |
| rat_prop | high | prop:prop_oil | rat:blancher | prop_oil_merged_MAT_atlas_2 / blancher (hips) | depth 9 mm | 1 | 90 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (ear_01L) | depth 9 mm | 1 | 312 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:blancher | prop_fruit_bowl_merged_FOOD_atlas_16 / blancher (forearmR) | depth 9 mm | 1 | 624 |  |
| poke:rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (footL) | depth 9 mm | 2 | 73.5-77.5 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (tail_02) | depth 8 mm | 3 | 354,402-408 |  |
| needle:rat_prop | high | prop:stand_porters_group | rat:porter_a | stand_porter_a_merged_MAT_atlas_2 / porter_a (toeR) | depth 8 mm | 3 | 518-524,554 |  |
| rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (spine_01) | depth 8 mm | 2 | 144,162 |  |
| poke:held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 9 mm | 1 | 72.5 |  |
| needle:rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (upper_armR/upper_armL) | depth 9 mm | 1 | 524 |  |
| poke:rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (forearmL) | depth 8 mm | 2 | 73.5-74.5 |  |
| rat_prop | high | obj:sponge | rat:scallion_wash | dyn_sponge_merged_MAT_atlas_2 / scallion_wash (head) | depth 9 mm | 1 | 30 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (footL) | depth 9 mm | 1 | 73.5 |  |
| needle:rat_prop | high | obj:wok | rat:noodle_cook | prop_wok_merged_MAT_atlas_2 / noodle_cook (upper_armR) | depth 9 mm | 1 | 512 |  |
| rat_prop | high | obj:scallions | rat:scallion_cut | scallions / scallion_cut (spine_01) | depth 9 mm | 1 | 48 |  |
| held_vs_surface | high | kitchen | obj:dish_whites | kitchen_counter / dish_whites | depth 9 mm | 1 | 360 |  |
| needle:rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (tail_14) | depth 7 mm | 6 | 134,152-164,326,380 |  |
| held_vs_surface | high | kitchen | obj:wok_spoon | kitchen_counter / spoon | depth 8 mm | 2 | 348,402 |  |
| needle:prop_prop | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 11 | 320-380 |  |
| poke:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 9 | 68.4-77.5,84-85.5 |  |
| needle:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 11 | 512-572 |  |
| poke:rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (hips/ear_01R) | depth 8 mm | 1 | 78.5 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 8 mm | 3 | 0-12 |  |
| rat_prop | high | obj:paring_knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (shinL) | depth 8 mm | 1 | 42 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01L) | depth 8 mm | 1 | 48 |  |
| rat_prop | high | obj:ice_bath | rat:scorer | prop_ice_bath_merged_MAT_atlas_2 / scorer (thighR) | depth 8 mm | 1 | 90 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (head) | depth 8 mm | 1 | 26 |  |
| needle:rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (toeL) | depth 7 mm | 4 | 338-344,368,380 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 2 | 18-24 |  |
| poke:rat_prop | high | obj:ice_bath | rat:peeler_2 | prop_ice_bath_merged_MAT_atlas_2 / peeler_2 (tail_01) | depth 8 mm | 2 | 67-68.4 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 3 | 0-12 |  |
| rat_prop | high | prop:prop_scallion_board | rat:scallion_cut | scallion_board / scallion_cut (finger_4_02R) | depth 5 mm | 8 | 120,162,210,228-234,264,282,450 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:scorer | tom_scored_skin / scorer (tail_05) | depth 7 mm | 2 | 77.5-78.5 |  |
| needle:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (thighR) | depth 6 mm | 7 | 134-140,152-164,182-188 |  |
| poke:held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged_MAT_atlas_2 / prop_board_merged_MAT_atlas_2 | depth 8 mm | 1 | 26 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 7 mm | 2 | 348,480 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (ear_01R) | depth 8 mm | 1 | 366 |  |
| poke:rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (tail_14) | depth 5 mm | 8 | 70.5-85.5 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_13) | depth 6 mm | 4 | 6-24 |  |
| rat_prop | high | obj:tomato_2 | rat:scorer | tom_scored_skin / scorer (tail_05) | depth 7 mm | 1 | 78 |  |
| rat_rat | high | rat:peeler_2 | rat:plater | peeler_2 / plater (tail_01/upper_armR) | depth 7 mm | 1 | 456 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 3 | 0-12 |  |
| needle:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (shinL) | depth 6 mm | 4 | 128,140,152-158 |  |
| poke:held_vs_surface | high | obj:egg_3 | obj:egg_4 | egg_whole / egg_whole | depth 7 mm | 1 | 82 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (forearmL) | depth 7 mm | 1 | 282 |  |
| poke:rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (tail_13) | depth 7 mm | 1 | 66.4 |  |
| needle:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (tail_01) | depth 5 mm | 8 | 134-140,152-164,176-188 |  |
| rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (spine_01) | depth 7 mm | 1 | 120 |  |
| rat_prop | high | obj:wok | rat:plater | prop_wok_merged_MAT_atlas_2 / plater (tail_01) | depth 7 mm | 1 | 492 |  |
| needle:rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (forearmL) | depth 7 mm | 1 | 128 |  |
| poke:rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_MAT_atlas_2 / peeler_1 (shoulderR) | depth 7 mm | 1 | 67 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 6 mm | 3 | 282,300-306 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (upper_armL) | depth 7 mm | 2 | 12,408 |  |
| rat_prop | high | obj:tomato_2 | rat:cracker_2 | tom_scored_skin / cracker_2 (shinR) | depth 7 mm | 1 | 84 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 1 | 150 |  |
| rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (ear_01R) | depth 7 mm | 2 | 36,594 |  |
| held_vs_surface | high | obj:dish_greens | obj:dish_whites | dish_greens / dish_whites | depth 7 mm | 1 | 354 |  |
| rat_prop | high | obj:wok_eggs | rat:chef | scrambled_egg / chef (hips) | depth 7 mm | 1 | 390 |  |
| poke:held_vs_surface | high | obj:carton | obj:egg_3 | carton / egg_whole | depth 6 mm | 2 | 82-82.4 |  |
| held_vs_surface | high | obj:bowl_1 | obj:bowl_2 | bowl_1 / bowl_2 | depth 7 mm | 1 | 276 |  |
| poke:rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (handR) | depth 6 mm | 2 | 69-70.5 |  |
| poke:rat_prop | high | prop:prop_garlic | rat:peeler_1 | prop_garlic_merged_FOOD_atlas_6 / peeler_1 (forearmR) | depth 6 mm | 1 | 78.5 |  |
| rat_prop | high | obj:egg_1 | rat:porter_b | egg_whole / porter_b (tail_03) | depth 6 mm | 1 | 378 |  |
| poke:rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_13) | depth 6 mm | 1 | 25.4 |  |
| needle:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (forearmL) | depth 6 mm | 1 | 170 |  |
| poke:held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 6 mm | 1 | 27.5 |  |
| rat_prop | high | prop:prop_egg_carton | rat:porter_b | prop_egg_carton_merged_FOOD_atlas_2 / porter_b (shinR) | depth 6 mm | 1 | 18 |  |
| held_vs_surface | high | obj:knife | obj:tomato_1 | dyn_knife_merged_MAT_atlas_2 / tom_quartered_0_2 | depth 6 mm | 1 | 294 |  |
| held_vs_surface | high | obj:egg_bowl | obj:oil_dish | egg_bowl / oil_dish | depth 6 mm | 1 | 324 |  |
| rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (head/hips) | depth 6 mm | 1 | 492 |  |
| rat_rat | high | rat:cracker_2 | rat:scorer | cracker_2 / scorer (tail_02/thighL) | depth 6 mm | 1 | 78 |  |
| rat_prop | high | prop:stand_chef | rat:blancher | stand_chef_merged_MAT_atlas_2 / blancher (spine_02) | depth 6 mm | 1 | 54 |  |
| held_vs_surface | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 2 | 30,396 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (shinR/ear_01R) | depth 6 mm | 1 | 396 |  |
| rat_rat | high | rat:porter_b | rat:scorer | porter_b / scorer (thighR/tail_01) | depth 6 mm | 1 | 582 |  |
| held_vs_surface | high | obj:bowl_1 | obj:bowl_3 | bowl_1 / bowl_3 | depth 5 mm | 2 | 300,528 |  |
| needle:rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (ear_01R) | depth 5 mm | 2 | 320,344 |  |
| rat_prop | high | obj:pot | rat:chopper | prop_pot_merged_MAT_atlas_2 / chopper (shoulderL) | depth 6 mm | 1 | 42 |  |
| rat_prop | high | obj:carton | rat:chopper | carton / chopper (upper_armR) | depth 6 mm | 1 | 294 |  |
| rat_prop | high | prop:stand_chef | rat:seasoner | stand_chef_merged_MAT_atlas_2 / seasoner (head) | depth 6 mm | 1 | 396 |  |
| rat_prop | high | misc:posters | rat:plater | ? / plater (ear_01R) | depth 6 mm | 1 | 486 |  |
| needle:rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (tail_14) | depth 6 mm | 1 | 146 |  |
| poke:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 5 mm | 1 | 86.5 |  |
| poke:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 2 | 25.4-26 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 1 | 234 |  |
| held_vs_holder | high | obj:plating_spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 5 mm | 1 | 438 |  |
| poke:rat_prop | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 5 mm | 1 | 84 |  |
| rat_prop | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 5 mm | 1 | 84 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 5 mm | 1 | 234 |  |
| needle:rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (tail_14) | depth 5 mm | 1 | 182 |  |
| poke:rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (shinL) | depth 5 mm | 1 | 66.4 |  |
| rat_prop | high | obj:plate_egg | rat:scallion_cut | plate_egg / scallion_cut (spine_02) | depth 5 mm | 1 | 336 |  |
| held_vs_surface | high | obj:scallions | prop:stand_porters_group | scal_whole_leaves / stand_porter_a_merged_MAT_atlas_2 | depth 5 mm | 1 | 24 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 1 | 330 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (shoulderL) | depth 5 mm | 1 | 60 |  |
| held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_blanched_skin | depth 5 mm | 1 | 174 |  |
| held_vs_surface | high | kitchen | obj:plate_egg | kitchen_counter / plate_egg | depth 5 mm | 1 | 396 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (forearmR) | depth 5 mm | 1 | 70.5 |  |
| needle:rat_prop | high | prop:prop_dish_rack | rat:porter_b | prop_dish_rack_merged_MAT_atlas_2 / porter_b (toeR) | depth 5 mm | 1 | 524 |  |
| rat_prop | high | obj:egg_3 | rat:scorer | egg_whole / scorer (tail_11) | depth 5 mm | 1 | 276 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:noodle_cook | prop_fruit_bowl_merged_MAT_atlas_2 / noodle_cook (tail_07) | depth 5 mm | 1 | 36 |  |
| held_vs_surface | high | obj:spider | obj:tomato_1 | dyn_spider_merged_MAT_atlas_2 / tom_scored_skin | depth 5 mm | 1 | 72 |  |
| held_vs_surface | high | obj:egg_bowl | prop:stand_chef | egg_bowl / stand_chef_merged_MAT_atlas_2 | depth 5 mm | 1 | 324 |  |
| rat_prop | high | obj:egg_2 | rat:porter_b | egg_whole / porter_b (tail_05) | depth 5 mm | 1 | 378 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (shinL) | depth 5 mm | 1 | 12 |  |
| rat_prop | high | prop:prop_serving_plate | rat:cracker_1 | prop_serving_plate_merged_MAT_atlas_2 / cracker_1 (finger_1_02R) | depth 5 mm | 1 | 354 |  |
| poke:rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (tail_05) | depth 5 mm | 1 | 71 |  |
| rat_prop | high | obj:tomato_2 | rat:cracker_1 | tom_scored_skin / cracker_1 (tail_11) | depth 4 mm | 1 | 54 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (forearmR) | depth 4 mm | 1 | 276 |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (head) | depth 4 mm | 1 | 306 |  |
| needle:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (shinL) | depth 4 mm | 1 | 128 |  |
| held_vs_surface | high | obj:dish_whites | prop:stand_chef | dish_whites / stand_chef_merged_MAT_atlas_2 | depth 4 mm | 1 | 360 |  |
| no_support | high | rat:scallion_wash |  |  |  | 1 | 552 |  |
| static_prop_prop | high | kitchen | prop:prop_shelf_dressing | kitchen_cabinets / prop_shelf_dressing_merged_FOOD_atlas_ds_8 | depth 18 mm | 3 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_basil | kitchen_wall / prop_basil_merged_FOOD_atlas_ds_8 | depth 12 mm | 2 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_rainwear | kitchen_wall / prop_rainwear_merged_MAT_atlas_2 | depth 12 mm | 1 | 0 |  |
| prop_prop | verify | kitchen | obj:tomato_3 | kitchen_wall / tom_scored_skin | depth 11 mm | 56 | 186,312-636 |  |
| rat_overlap | high | rat:taster | rat:chopper |  | dist 0.0384 m | 1 | 90 |  |
| rat_overlap | high | rat:taster | rat:cracker_1 |  | dist 0.0282 m | 1 | 324 |  |
| poke:rat_overlap | high | rat:scorer | rat:chopper |  | dist 0.0287 m | 1 | 77.5 |  |
| zfight_hint | high | kitchen | prop:prop_cookbooks | kitchen_room / prop_cookbooks_merged_MAT_atlas_2 |  | 1 | undefined |  |

## Allowlisted
- prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (56)
- prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (56)
- prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (69)
- prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (73)
- prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (55)
- rat_prop obj:bowl_1 / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:bowl_3 / obj:plating_spider: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- needle:prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (33)
- needle:prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (33)
- prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- needle:prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (22)
- prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (77)
- prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (73)
- prop_prop obj:bowl_3 / obj:noodle_clump_3: §gate (b): authored hand/tool contact only: food in its vessel (1)
- prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (69)
- needle:prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_holder obj:dish_greens / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- held_vs_surface obj:plating_spider / obj:pot: §gate (b): authored hand/tool contact only: tool tip in its vessel (4)
- prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- needle:prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (22)
- prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (69)
- needle:prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- poke:rat_prop obj:dish_whites / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (67)
- prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- needle:prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (33)
- needle:prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (33)
- needle:prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- poke:held_vs_surface obj:ice_bath / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
- rat_prop obj:tomato_2 / rat:peeler_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- rat_prop obj:tomato_2 / rat:blancher: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_holder obj:bowl_1 / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_holder obj:oil_dish / rat:chef: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:ice_bath / obj:tomato_2: §gate (b): authored hand/tool contact only: food in its vessel (1)
- poke:held_vs_surface obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (4)
- rat_prop obj:bowl_3 / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- poke:prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (10)
- needle:prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_holder obj:dish_whites / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- poke:rat_prop obj:bowl_3 / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_holder obj:bowl_1 / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:held_vs_holder obj:egg_2 / rat:cracker_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- prop_prop obj:egg_4 / obj:wok: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_holder obj:bowl_1 / rat:porter_b: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- rat_prop obj:towel / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (5)
- poke:prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (11)
- poke:held_vs_surface obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- poke:prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (2)
- held_vs_surface obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- needle:prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (11)
- held_vs_surface obj:ice_bath / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (2)
- held_vs_surface obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_holder obj:bowl_2 / rat:porter_b: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- held_vs_holder obj:egg_2 / rat:cracker_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:pot / obj:spider: §gate (b): authored hand/tool contact only: tool tip in its vessel (2)
- prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_surface obj:pot / obj:tomato_3: §gate (b): authored hand/tool contact only: food in its vessel (1)
- prop_prop obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- held_vs_surface obj:pot / obj:tomato_2: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_holder obj:spider / rat:blancher: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_3 / obj:wok: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_holder obj:bowl_1 / rat:scallion_wash: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop kitchen / obj:egg_1: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (16)
- prop_prop kitchen / obj:egg_2: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (16)
- prop_prop kitchen / obj:egg_3: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (16)
- prop_prop kitchen / obj:egg_4: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (16)
