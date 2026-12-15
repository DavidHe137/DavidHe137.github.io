# QA audit: dir_accdbd7_s2

- commit: `accdbd7 HEAD`, quality=low, every 2 s over 0-720 s, cams default,counter; runtime 468 s
- **FAIL**: 548 open issue groups (rat_prop 218, needle:rat_prop 25, rat_float 16, rat_sunk 29, poke:rat_prop 38, held_vs_surface 35, held_vs_holder 47, needle:held_vs_surface 3, poke:rat_sunk 2, poke:rat_float 2, needle:held_vs_holder 3, poke:held_vs_surface 6, obj_float 2, needle:rat_rat 2, rat_rat 53, prop_prop 28, needle:prop_prop 4, poke:rat_rat 7, poke:held_vs_holder 5, poke:obj_float 1, poke:prop_prop 4, no_support 4, poke:no_support 1, teleport 1, rat_stacked 1, rat_overlap 5, audit_stale_skin 5, poke:audit_stale_skin 1); 93 allowlisted
- **DONE gate: NOT MET**: 277 episode failures {"visible >= 10 mm":216,"prop inside furniture":19,"float/sunk >= 10 mm":42}, render 0, page errors 0, director warnings 0, pokes not reacting 0 (full list: [gate_failures.md](gate_failures.md))
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=140,350,560, 127 samples through the break (issues tagged scenario); pokes porter_bx1@47 cracker_2x1@94 platerx1@101 scallion_washx1@108 porter_ax1@116 scorerx1@124 cracker_1x4@131
- contact sheets: [default 0-672](sheet_default_01.jpg) · [counter 0-672](sheet_counter_01.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 596 (plus 274 hidden ones ≥ 1 cm, 1167 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | rat_float | rat:peeler_1 | kitchen | 606-606 | 2 / 2 | 232 mm | wide |  / kitchen_counter | [crop](episodes/01_rat_float_rat-peeler_1_kitchen_t606.jpg) |
| 2 | needle:rat_rat | rat:chef | rat:taster | 350-410 | 54 / 62 | 22 mm | default,wide | chef / taster (finger_4_02L/spine_02) | [crop](episodes/02_needle-rat_rat_rat-chef_rat-taster_t358.jpg) |
| 3 | rat_float | rat:noodle_cook | kitchen | 568-568 | 2 / 2 | 81 mm | default |  / kitchen_cabinets | [crop](episodes/03_rat_float_rat-noodle_cook_kitchen_t568.jpg) |
| 4 | rat_float | rat:blancher | kitchen | 34-34 | 2 / 2 | 81 mm | default,wide |  / kitchen_cabinets | [crop](episodes/04_rat_float_rat-blancher_kitchen_t34.jpg) |
| 5 | rat_float | rat:noodle_cook | kitchen | 290-334 | 42 / 46 | 15 mm | default |  / kitchen_cabinets | [crop](episodes/05_rat_float_rat-noodle_cook_kitchen_t330.jpg) |
| 6 | rat_sunk | rat:porter_a | prop:prop_candle | 306-306 | 2 / 2 | 59 mm | counter |  / candle_wax | [crop](episodes/06_rat_sunk_rat-porter_a_prop-prop_candle_t306.jpg) |
| 7 | rat_sunk | rat:scorer | obj:compost | 298-298 | 2 / 2 | 58 mm | wide |  / compost_bowl | [crop](episodes/07_rat_sunk_rat-scorer_obj-compost_t298.jpg) |
| 8 | rat_float | rat:plater | kitchen | 618-618 | 2 / 2 | 55 mm | default,wide |  / kitchen_cabinets | [crop](episodes/08_rat_float_rat-plater_kitchen_t618.jpg) |
| 9 | rat_sunk | rat:seasoner | prop:props_glass_merged | 684-684 | 2 / 2 | 51 mm | default,counter,wide |  / props_glass_merged | [crop](episodes/09_rat_sunk_rat-seasoner_prop-props_glass_merged_t684.jpg) |
| 10 | rat_sunk | rat:taster | obj:ice_bath | 454-454 | 2 / 2 | 51 mm | wide |  / prop_ice_bath_merged_MAT_atlas_2 | [crop](episodes/10_rat_sunk_rat-taster_obj-ice_bath_t454.jpg) |
| 11 | rat_sunk | rat:blancher | prop:props_glass_merged | 92-92 | 2 / 2 | 50 mm | default,wide |  / props_glass_merged | [crop](episodes/11_rat_sunk_rat-blancher_prop-props_glass_merged_t92.jpg) |
| 12 | needle:rat_prop | obj:spider | rat:plater | 576-604 | 26 / 30 | 13 mm | default | dyn_spider_merged_MAT_atlas_2 / plater (chest) | [crop](episodes/12_needle-rat_prop_obj-spider_rat-plater_t590.jpg) |
| 13 | rat_sunk | rat:seasoner | prop:props_glass_merged | 514-518 | 4 / 6 | 33 mm | default |  / props_glass_merged | [crop](episodes/13_rat_sunk_rat-seasoner_prop-props_glass_merged_t514.jpg) |
| 14 | rat_sunk | rat:seasoner | prop:props_glass_merged | 550-550 | 2 / 2 | 46 mm | default |  / props_glass_merged | [crop](episodes/14_rat_sunk_rat-seasoner_prop-props_glass_merged_t550.jpg) |
| 15 | rat_prop | obj:bowl_3 | rat:plater | 478-480 | 2 / 4 | 45 mm | default,counter,wide | bowl_3 / plater (ear_01L) | [crop](episodes/15_rat_prop_obj-bowl_3_rat-plater_t478.jpg) |
| 16 | held_vs_holder | obj:bowl_1 | rat:peeler_1 | 622-626 | 4 / 6 | 31 mm | wide,default | bowl_1 / peeler_1 (upper_armL) | [crop](episodes/16_held_vs_holder_obj-bowl_1_rat-peeler_1_t622.jpg) |
| 17 | prop_prop | obj:knife | obj:tomato_2 | 326-342 | 18 / 18 | 13 mm | default,wide | dyn_knife_merged_MAT_atlas_2 / tom_quartered_1_2 | [crop](episodes/17_prop_prop_obj-knife_obj-tomato_2_t342.jpg) |
| 18 | rat_sunk | rat:seasoner | prop:props_glass_merged | 650-650 | 2 / 2 | 38 mm | default |  / props_glass_merged | [crop](episodes/18_rat_sunk_rat-seasoner_prop-props_glass_merged_t650.jpg) |
| 19 | needle:held_vs_holder | obj:egg_bowl | rat:chef | 350-410 | 8 / 62 | 19 mm | wide | egg_bowl / chef (spine_02) | [crop](episodes/19_needle-held_vs_holder_obj-egg_bowl_rat-chef_t394.jpg) |
| 20 | rat_float | rat:peeler_2 | kitchen | 242-242 | 2 / 2 | 38 mm | default,wide |  / kitchen_counter | [crop](episodes/20_rat_float_rat-peeler_2_kitchen_t242.jpg) |
| 21 | rat_sunk | rat:porter_b | kitchen | 378-382 | 2 / 6 | 36 mm | wide |  / kitchen_cabinets | [crop](episodes/21_rat_sunk_rat-porter_b_kitchen_t382.jpg) |
| 22 | rat_prop | obj:bowl_3 | rat:plater | 440-440 | 2 / 2 | 36 mm | default,counter,wide | bowl_3 / plater (thighL) | [crop](episodes/22_rat_prop_obj-bowl_3_rat-plater_t440.jpg) |
| 23 | rat_sunk | rat:cracker_1 | obj:towel | 16-16 | 2 / 2 | 35 mm | wide |  | [crop](episodes/23_rat_sunk_rat-cracker_1_obj-towel_t16.jpg) |
| 24 | rat_float | rat:porter_b | obj:compost | 396-396 | 2 / 2 | 35 mm | wide |  / compost_contents | [crop](episodes/24_rat_float_rat-porter_b_obj-compost_t396.jpg) |
| 25 | rat_prop | obj:plating_spider | rat:plater | 450-454 | 4 / 6 | 24 mm | default | spider_basket / plater (ear_01L) | [crop](episodes/25_rat_prop_obj-plating_spider_rat-plater_t450.jpg) |
| 26 | needle:rat_prop | kitchen | rat:seasoner | 354-378 | 22 / 26 | 10 mm | default,counter,wide | kitchen_cabinets / seasoner (ear_01R) | [crop](episodes/26_needle-rat_prop_kitchen_rat-seasoner_t374.jpg) |
| 27 | held_vs_holder | obj:tomato_2 | rat:peeler_2 | 236-240 | 4 / 6 | 24 mm | counter,wide | tom_peeled_flesh / peeler_2 (head) | [crop](episodes/27_held_vs_holder_obj-tomato_2_rat-peeler_2_t238.jpg) |
| 28 | rat_prop | obj:bowl_1 | rat:scallion_cut | 570-570 | 2 / 2 | 34 mm | counter,wide | bowl_1 / scallion_cut (head) | [crop](episodes/28_rat_prop_obj-bowl_1_rat-scallion_cut_t570.jpg) |
| 29 | rat_sunk | rat:cracker_1 | obj:towel | 40-40 | 2 / 2 | 34 mm | wide |  | [crop](episodes/29_rat_sunk_rat-cracker_1_obj-towel_t40.jpg) |
| 30 | poke:rat_float | rat:blancher | kitchen | 96.5-97.5 | 4 / 3 | 24 mm | default,wide |  / kitchen_cabinets | [crop](episodes/30_poke-rat_float_rat-blancher_kitchen_t97.5.jpg) |
| 31 | rat_prop | kitchen | rat:blancher | 570-576 | 6 / 8 | 19 mm | default,wide | kitchen_cabinets / blancher (thighR) | [crop](episodes/31_rat_prop_kitchen_rat-blancher_t574.jpg) |
| 32 | rat_prop | obj:bowl_3 | rat:porter_a | 614-614 | 2 / 2 | 33 mm | default | bowl_3 / porter_a (ear_01R) | [crop](episodes/32_rat_prop_obj-bowl_3_rat-porter_a_t614.jpg) |
| 33 | rat_prop | obj:bowl_1 | rat:scallion_cut | 492-494 | 4 / 4 | 23 mm | default,counter,wide | bowl_1 / scallion_cut (head) | [crop](episodes/33_rat_prop_obj-bowl_1_rat-scallion_cut_t492.jpg) |
| 34 | rat_sunk | rat:seasoner | prop:props_glass_merged | 382-382 | 2 / 2 | 32 mm | default |  / props_glass_merged | [crop](episodes/34_rat_sunk_rat-seasoner_prop-props_glass_merged_t382.jpg) |
| 35 | rat_sunk | rat:seasoner | prop:props_glass_merged | 484-484 | 2 / 2 | 31 mm | default |  / props_glass_merged | [crop](episodes/35_rat_sunk_rat-seasoner_prop-props_glass_merged_t484.jpg) |
| 36 | rat_sunk | rat:seasoner | prop:props_glass_merged | 506-506 | 2 / 2 | 31 mm | default |  / props_glass_merged | [crop](episodes/36_rat_sunk_rat-seasoner_prop-props_glass_merged_t506.jpg) |
| 37 | rat_sunk | rat:seasoner | prop:props_glass_merged | 542-542 | 2 / 2 | 31 mm | default |  / props_glass_merged | [crop](episodes/37_rat_sunk_rat-seasoner_prop-props_glass_merged_t542.jpg) |
| 38 | rat_sunk | rat:seasoner | prop:props_glass_merged | 562-562 | 2 / 2 | 31 mm | default |  / props_glass_merged | [crop](episodes/38_rat_sunk_rat-seasoner_prop-props_glass_merged_t562.jpg) |
| 39 | poke:held_vs_surface | kitchen | obj:spider | 132.4-137.5 | 4 / 7.1 | 22 mm | default,wide | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | [crop](episodes/39_poke-held_vs_surface_kitchen_obj-spider_t135.jpg) |
| 40 | rat_rat | rat:blancher | rat:noodle_cook | 6-10 | 4 / 6 | 21 mm | default,wide | blancher / noodle_cook (spine_01/forearmR) | [crop](episodes/40_rat_rat_rat-blancher_rat-noodle_cook_t10.jpg) |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (head) | depth 33 mm | 59 | 6,12,28,48,54,82,90,108,122,152,192,224,… |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 28 mm | 124 | 0-4,10,96-334 |  |
| needle:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 31 mm | 39 | 140-200,560,586-590,598-600,616-618 |  |
| needle:rat_prop | high | kitchen | rat:plater | kitchen_cabinets / plater (tail_02) | depth 32 mm | 33 | 166,174,560-620 |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | gap 81 mm | 27 | 8,104-106,290-334,568 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (spine_01) | depth 22 mm | 155 | 0-50,54-72,82-98,116-126,134-164,210,218… |  |
| rat_sunk | high | rat:seasoner | prop:props_glass_merged |  / props_glass_merged | depth 51 mm | 12 | 218,382,484,496,506,514,518,542,550,562,… |  |
| rat_prop | high | obj:spider | rat:plater | spider_basket / plater (head) | depth 21 mm | 50 | 4-8,12-24,28-46,52-78,82-84,88-94,98-102… |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (finger_4_02R) | depth 20 mm | 62 | 6,12,28,32-34,40,46-48,54,60,64-66,80-82… |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_counter / noodle_cook (hips) | depth 19 mm | 103 | 4,8-10,18,86-90,104-106,114,118,124,128-… |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (thighR) | depth 33 mm | 10 | 130,138,220,292,298,322,330,600,618,630 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (head) | depth 34 mm | 6 | 406,492-494,502,570,582 |  |
| rat_float | high | rat:plater | kitchen |  / kitchen_cabinets | gap 55 mm | 5 | 536,558,562,570,618 |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_02) | depth 26 mm | 28 | 96.5-97.5,101.4-104.5,108.4-111.5,116.4-… |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_cabinets | depth 36 mm | 4 | 12,366,378,382 |  |
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (ear_01L) | depth 28 mm | 21 | 50,54,104,140,160,212,218,222,238,258-26… |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 81 mm | 3 | 34,64,98 |  |
| held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 37 mm | 3 | 88-90,390 |  |
| held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 41 mm | 3 | 88-90,392 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (ear_01L) | depth 45 mm | 3 | 440,478-480 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (head) | depth 50 mm | 3 | 454,466,544 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (upper_armR) | depth 43 mm | 3 | 620-622,626 |  |
| needle:held_vs_surface | high | obj:plating_spider | prop:stand_noodle_cook | dyn_spider_merged_MAT_atlas_2 / stand_noodle_cook_body | depth 24 mm | 30 | 352-410 |  |
| rat_sunk | high | rat:cracker_1 | obj:towel |  | depth 35 mm | 2 | 16,40 |  |
| held_vs_surface | high | obj:bowl_1 | obj:pot | bowl_1 / prop_pot_merged_MAT_atlas_2 | depth 34 mm | 2 | 88-90 |  |
| rat_float | high | rat:peeler_2 | kitchen |  / kitchen_counter | gap 38 mm | 2 | 202,242 |  |
| rat_sunk | high | rat:peeler_2 | obj:tomato_2 |  / tom_peeled_flesh | depth 36 mm | 2 | 226,234 |  |
| rat_sunk | high | rat:scorer | obj:tomato_3 |  / tom_quartered_2_1 | depth 42 mm | 2 | 310-312 |  |
| poke:rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 35 mm | 2 | 103.5,126.5 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (ear_01R) | depth 33 mm | 2 | 328,614 |  |
| rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 35 mm | 1 | 2 |  |
| rat_sunk | high | rat:porter_a | prop:prop_bowls |  / prop_bowls_merged_MAT_atlas_2 | depth 58 mm | 1 | 14 |  |
| rat_sunk | high | rat:cracker_2 | obj:tomato_1 |  / tom_scored_skin | depth 35 mm | 1 | 68 |  |
| rat_sunk | high | rat:blancher | prop:props_glass_merged |  / props_glass_merged | depth 50 mm | 1 | 92 |  |
| rat_sunk | high | rat:peeler_1 | obj:tomato_3 |  / tom_blanched_skin | depth 50 mm | 1 | 262 |  |
| rat_sunk | high | rat:scorer | obj:compost |  / compost_bowl | depth 58 mm | 1 | 298 |  |
| rat_sunk | high | rat:porter_a | prop:prop_candle |  / candle_wax | depth 59 mm | 1 | 306 |  |
| rat_sunk | high | rat:chopper | obj:tomato_2 |  / tom_quartered_2_1 | depth 41 mm | 1 | 336 |  |
| rat_float | high | rat:porter_b | obj:compost |  / compost_contents | gap 35 mm | 1 | 396 |  |
| rat_sunk | high | rat:taster | obj:ice_bath |  / prop_ice_bath_merged_MAT_atlas_2 | depth 51 mm | 1 | 454 |  |
| rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (head) | depth 50 mm | 1 | 462 |  |
| rat_prop | high | obj:bowl_1 | rat:noodle_cook | bowl_1 / noodle_cook (ear_01R) | depth 48 mm | 1 | 598 |  |
| rat_sunk | high | rat:porter_a | kitchen |  / kitchen_counter | depth 35 mm | 1 | 600 |  |
| rat_float | high | rat:peeler_1 | kitchen |  / kitchen_counter | gap 232 mm | 1 | 606 |  |
| held_vs_surface | high | obj:bowl_1 | obj:bowl_3 | bowl_1 / bowl_3 | depth 50 mm | 1 | 628 |  |
| poke:rat_float | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | gap 34 mm | 1 | 104.5 |  |
| rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 31 mm | 8 | 120,142,170,186,216,276,364,672 |  |
| needle:rat_prop | high | obj:spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (thighR) | depth 18 mm | 46 | 142-200,576-592,596,600-604,614-618 |  |
| needle:held_vs_holder | high | obj:spider | rat:blancher | spider_basket / blancher (shinL) | depth 23 mm | 31 | 140-200 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (spine_01) | depth 26 mm | 21 | 47.4-50.5,94.4-97.5,110.5,116.4-119.5,12… |  |
| poke:held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets / prop_pot_merged_MAT_atlas_2 | depth 30 mm | 6 | 94.4-97.5,101.4-102 |  |
| held_vs_holder | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (upper_armL) | depth 31 mm | 4 | 594,602,622,626 |  |
| obj_float | high | obj:spider |  |  | gap 15 mm | 56 | 0-110 |  |
| needle:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_02) | depth 22 mm | 31 | 140-200 |  |
| needle:held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_02) | depth 21 mm | 31 | 350-410 |  |
| needle:rat_rat | high | rat:chef | rat:taster | chef / taster (finger_4_02L/spine_02) | depth 22 mm | 28 | 350,354-380,384-402,406-410 |  |
| rat_prop | high | obj:egg_bowl | rat:seasoner | egg_bowl / seasoner (hips) | depth 30 mm | 2 | 182,438 |  |
| poke:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (toeR) | depth 25 mm | 15 | 103.5-104.5,108.4-111.5,117-118.5,125,13… |  |
| needle:rat_prop | high | obj:egg_bowl | rat:taster | beaten_foam / taster (thighR) | depth 19 mm | 31 | 350-410 |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (footR) | depth 23 mm | 18 | 350-352,358-368,424,436,450,524-530,542,… |  |
| rat_prop | high | obj:towel | rat:cracker_1 | towel / cracker_1 (forearmR) | depth 18 mm | 34 | 0-8,12-22,28-42,162,172,252,260,306,314,… |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (hips/head) | depth 26 mm | 6 | 342,356,368-370,424,446 |  |
| rat_prop | high | prop:prop_jars | rat:porter_b | prop_jars_merged_FOOD_atlas_5 / porter_b (hips) | depth 28 mm | 1 | 406 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (hips) | depth 27 mm | 4 | 16-22 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_quartered_2_1 / chopper (spine_01) | depth 24 mm | 13 | 52,92-98,124-126,134,140,150,164,336-338 |  |
| rat_rat | high | rat:porter_a | rat:seasoner | porter_a / seasoner (shinR/hips) | depth 27 mm | 2 | 290,308 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (tail_13) | depth 11 mm | 60 | 110-112,116-120,124-126,130-132,138-140,… |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (thighR) | depth 17 mm | 31 | 350-410 |  |
| held_vs_holder | high | obj:oil_dish | rat:chef | oil_dish / chef (neck) | depth 27 mm | 2 | 342,346 |  |
| needle:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (forearmL) | depth 11 mm | 54 | 142-150,154-156,160-162,172-176,188-194,… |  |
| obj_float | high | obj:scallions |  |  | gap 23 mm | 13 | 0-22,46 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 16 | 0-4,318-342 |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 25 mm | 6 | 490-492,502-504,516,526 |  |
| rat_sunk | high | rat:scallion_wash | kitchen |  / kitchen_counter | depth 26 mm | 1 | 618 |  |
| rat_prop | high | obj:oil_dish | rat:porter_a | oil_dish / porter_a (thighR) | depth 26 mm | 1 | 382 |  |
| rat_rat | high | rat:noodle_cook | rat:plater | noodle_cook / plater (thighL/hips) | depth 25 mm | 3 | 0-2,612 |  |
| rat_float | high | rat:porter_b | kitchen |  / kitchen_cabinets | gap 26 mm | 1 | 376 |  |
| rat_rat | high | rat:porter_a | rat:scallion_cut | porter_a / scallion_cut (upper_armL/spine_01) | depth 26 mm | 1 | 394 |  |
| rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (finger_1_02R) | depth 19 mm | 20 | 2,28,38,48,116,158,198,228,234-236,260-2… |  |
| needle:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_10) | depth 22 mm | 12 | 140,156,162-164,168-172,188-194,198 |  |
| needle:rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (tail_05) | depth 22 mm | 10 | 350,572,580,584,588,592,598-602,606 |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (ear_01L) | depth 24 mm | 3 | 392-396 |  |
| needle:rat_prop | high | obj:tomato_1 | rat:blancher | tom_scored_skin / blancher (shinL) | depth 15 mm | 30 | 142-200 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (toeR) | depth 24 mm | 5 | 498,508,518,692,708 |  |
| held_vs_holder | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (hips) | depth 25 mm | 2 | 70,90 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 180 | 360-718 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 3 | 214-218 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 3 | 6-10 |  |
| held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 3 | 16-20 |  |
| rat_prop | high | obj:tomato_3 | rat:noodle_cook | tom_scored_skin / noodle_cook (spine_01) | depth 24 mm | 2 | 82-84 |  |
| rat_prop | high | obj:plating_spider | rat:plater | spider_basket / plater (ear_01L) | depth 24 mm | 2 | 450,454 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (hips) | depth 23 mm | 7 | 350,360-368,420 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 3 | 194-198 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 3 | 236-240 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 3 | 278-282 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (hips) | depth 24 mm | 4 | 372,380,386,436 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 2 | 174-176 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 2 | 256-258 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 24 mm | 3 | 0-4 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 2 | 6-8 |  |
| rat_rat | high | rat:plater | rat:seasoner | plater / seasoner (spine_01/ear_01L) | depth 24 mm | 3 | 426,530,534 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (forearmR) | depth 23 mm | 4 | 18,40,326,342 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_14) | depth 18 mm | 21 | 2-42 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (hips/forearmL) | depth 23 mm | 4 | 320,600,610-612 |  |
| poke:rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 24 mm | 2 | 96.5-97.5 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 360 | 0-718 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 93 | 140-200,350-410,560-620 |  |
| rat_float | high | rat:taster | prop:stand_chef |  / stand_chef_merged_MAT_atlas_2 | gap 23 mm | 2 | 382,428 |  |
| rat_prop | high | obj:compost | rat:noodle_cook | compost_contents / noodle_cook (hips) | depth 24 mm | 1 | 610 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 21 mm | 8 | 0-14 |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (ear_01L) | depth 21 mm | 7 | 49.5-50.5,104.5,119.5,132.4-135 |  |
| rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (upper_armL/spine_01) | depth 23 mm | 3 | 184,234,290 |  |
| poke:held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 22 mm | 6 | 116.4-117,132.4,135-137.5 |  |
| rat_sunk | high | rat:porter_a | obj:egg_bowl |  / egg_bowl | depth 23 mm | 1 | 380 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (hips) | depth 23 mm | 2 | 226,234 |  |
| poke:rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (thighR/spine_01) | depth 23 mm | 1 | 95 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 61 | 112-124,130-142,146,152-166,170-184,188,… |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 180 | 360-718 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (thighR) | depth 22 mm | 2 | 592,616 |  |
| needle:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 62 | 350-410,560-620 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_FOOD_atlas_16 / porter_b (shinL) | depth 22 mm | 2 | 402-404 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_01) | depth 21 mm | 4 | 350-352,356-358 |  |
| held_vs_surface | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 22 mm | 1 | 300 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (spine_01/spine_02) | depth 22 mm | 1 | 434 |  |
| held_vs_surface | high | obj:plating_spider | obj:spider | dyn_spider_merged_MAT_atlas_2 / spider_basket | depth 21 mm | 4 | 186-190,228 |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (thighR) | depth 21 mm | 4 | 342,432-434,442 |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (head/spine_02) | depth 20 mm | 6 | 28,34,368,570,676,698 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (spine_01/finger_1_02L) | depth 21 mm | 4 | 350,368,382,402 |  |
| held_vs_holder | high | obj:colander | rat:plater | colander_body / plater (spine_02) | depth 21 mm | 4 | 434-438,482 |  |
| rat_prop | high | obj:tomato_3 | rat:chopper | tom_peeled_flesh / chopper (ear_01R) | depth 21 mm | 3 | 300,304,336 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (thighL) | depth 21 mm | 3 | 68-70,122 |  |
| poke:held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 5 | 101.4-103.5,116.4-117 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (hips) | depth 21 mm | 2 | 94.4-95 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (forearmL) | depth 22 mm | 1 | 262 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_a_merged_MAT_atlas_2 / porter_b (ear_01L) | depth 20 mm | 6 | 40,62-64,286,418,552 |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 185 | 0-64,410,418-718 |  |
| rat_rat | high | rat:seasoner | rat:taster | seasoner / taster (thighL/shinL) | depth 21 mm | 2 | 172,436 |  |
| rat_rat | high | rat:plater | rat:taster | plater / taster (spine_01/head) | depth 21 mm | 1 | 514 |  |
| poke:held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 4 | 47.4-50.5 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (handL/spine_02) | depth 21 mm | 2 | 332,372 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 3 | 100-104 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (spine_01/forearmR) | depth 21 mm | 2 | 6,10 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (thighL) | depth 20 mm | 4 | 354-358,368 |  |
| rat_prop | high | obj:plate_egg | rat:scallion_cut | plate_egg / scallion_cut (spine_01) | depth 21 mm | 1 | 386 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 3 | 128-130,144 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 21 mm | 2 | 132,140 |  |
| rat_sunk | high | rat:cracker_1 | obj:wok_spoon |  / spoon | depth 21 mm | 1 | 478 |  |
| needle:rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 21 mm | 1 | 140 |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 2 | 48-50 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (tail_05) | depth 20 mm | 3 | 426-428,434 |  |
| held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 2 | 74-76 |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (head) | depth 12 mm | 26 | 12,26,42,54,68,90,110-112,126,150,208,31… |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (upper_armR) | depth 18 mm | 8 | 24-26,30-40 |  |
| rat_prop | high | obj:egg_2 | rat:porter_b | egg_whole / porter_b (spine_01) | depth 21 mm | 1 | 28 |  |
| needle:rat_prop | high | obj:tomato_1 | rat:plater | tom_scored_skin / plater (hips) | depth 11 mm | 30 | 142-200 |  |
| needle:held_vs_surface | high | kitchen | obj:plating_spider | kitchen_cabinets / spider_basket | depth 11 mm | 30 | 352-410 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (thighR) | depth 17 mm | 10 | 342-344,348-350,360,372-380 |  |
| poke:held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 1 | 127.5 |  |
| rat_float | high | rat:chef | prop:prop_serving_plate |  / prop_serving_plate_merged_MAT_atlas_2 | gap 20 mm | 1 | 570 |  |
| held_vs_holder | high | obj:dish_whites | rat:taster | dish_whites / taster (forearmR) | depth 20 mm | 2 | 398,402 |  |
| rat_prop | high | prop:prop_pepper | rat:blancher | prop_pepper_merged_MAT_atlas_2 / blancher (tail_14) | depth 20 mm | 1 | 198 |  |
| poke:obj_float | high | obj:spider |  |  | gap 15 mm | 15 | 47.4-50.5,94.4-97.5,101.4-104.5,108.4-11… |  |
| poke:rat_prop | high | obj:spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (neck) | depth 16 mm | 12 | 47.4,50.5,95-97.5,101.4-104.5,108.4-110.… |  |
| needle:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (tail_05) | depth 12 mm | 25 | 140-142,146,150-162,166,170,174-198 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (ear_01L) | depth 18 mm | 8 | 24-26,30-40 |  |
| rat_rat | high | rat:noodle_cook | rat:peeler_1 | noodle_cook / peeler_1 (thighR/finger_1_02L) | depth 20 mm | 1 | 14 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (forearmL) | depth 20 mm | 1 | 338 |  |
| rat_float | high | rat:porter_a | kitchen |  / kitchen_counter | gap 18 mm | 5 | 2,8,296,388,408 |  |
| rat_sunk | high | rat:scallion_wash | prop:prop_garlic |  / prop_garlic_merged_FOOD_atlas_6 | depth 19 mm | 1 | 626 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (ear_01L) | depth 17 mm | 8 | 24-26,30-40 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (hips/head) | depth 19 mm | 3 | 38,626,676 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (shinR/hips) | depth 19 mm | 1 | 40 |  |
| rat_rat | high | rat:blancher | rat:peeler_2 | blancher / peeler_2 (hips/thighR) | depth 19 mm | 2 | 14,60 |  |
| rat_sunk | high | rat:blancher | prop:stand_reader |  / stand_reader_merged_MAT_atlas_2 | depth 19 mm | 1 | 684 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 3 | 0-4 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (shinL) | depth 14 mm | 16 | 86,96,188,202,248,272,290,306,468,476,48… |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (spine_01) | depth 18 mm | 3 | 42,380-382 |  |
| prop_prop | high | kitchen | obj:noodle_clump_3 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 18 mm | 2 | 462-464 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 47.4-50.5,94.4-97.5,101.4-104.5,108.4-11… |  |
| needle:prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 31 | 560-620 |  |
| rat_prop | high | obj:wok_eggs | rat:porter_a | scrambled_egg / porter_a (spine_02) | depth 18 mm | 1 | 382 |  |
| held_vs_holder | high | obj:plate_egg | rat:taster | plate_egg / taster (spine_02) | depth 18 mm | 1 | 432 |  |
| rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (tail_03/spine_01) | depth 18 mm | 1 | 658 |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (tail_01) | depth 11 mm | 23 | 128,138,144,152,180,206,222,336,348,356,… |  |
| rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (head/thighL) | depth 18 mm | 1 | 394 |  |
| needle:rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (footR) | depth 8 mm | 32 | 350-410,618 |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (ear_01R) | depth 18 mm | 1 | 608 |  |
| held_vs_holder | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01L) | depth 18 mm | 2 | 156-158 |  |
| rat_rat | high | rat:blancher | rat:taster | blancher / taster (spine_01/spine_01) | depth 18 mm | 2 | 164,250 |  |
| needle:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (shinL) | depth 9 mm | 29 | 144-200 |  |
| rat_prop | high | prop:prop_bowls | rat:porter_a | prop_bowls_merged_MAT_atlas_2 / porter_a (spine_01) | depth 18 mm | 1 | 14 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (thighR) | depth 18 mm | 1 | 96 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 17 mm | 3 | 296-298,318 |  |
| rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (spine_01) | depth 18 mm | 1 | 400 |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (spine_02) | depth 14 mm | 11 | 24,36-38,62,196,314-316,334,390,622,630 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (spine_01) | depth 16 mm | 5 | 296,306-310,618 |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (thighL) | depth 15 mm | 9 | 44-48,54,62,342,350,372,686 |  |
| rat_prop | high | obj:carton | rat:chopper | carton / chopper (ear_01R) | depth 17 mm | 2 | 324-326 |  |
| rat_float | high | rat:porter_a | prop:prop_bowls |  / prop_bowls_merged_MAT_atlas_2 | gap 17 mm | 1 | 26 |  |
| rat_sunk | high | rat:porter_b | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 17 mm | 1 | 64 |  |
| poke:rat_sunk | high | rat:noodle_cook | obj:long_chopsticks |  / dyn_chopsticks_b | depth 17 mm | 1 | 108.4 |  |
| held_vs_surface | high | obj:pot | prop:prop_fruit_bowl | prop_pot_merged_MAT_atlas_2 / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 17 mm | 2 | 400-402 |  |
| rat_prop | high | obj:ice_bath | rat:chef | prop_ice_bath_merged_MAT_atlas_2 / chef (tail_01) | depth 17 mm | 2 | 426,430 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_FOOD_atlas_6 / seasoner (head) | depth 16 mm | 3 | 172,184-186 |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (forearmL/head) | depth 17 mm | 2 | 426,430 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (ear_01R/thighL) | depth 17 mm | 2 | 118.5-119.5 |  |
| poke:held_vs_surface | high | obj:carton | obj:egg_4 | carton / egg_whole | depth 17 mm | 2 | 126.5-127.5 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (footL) | depth 17 mm | 1 | 372 |  |
| rat_rat | high | rat:blancher | rat:plater | blancher / plater (ear_01R/shoulderL) | depth 16 mm | 5 | 0,114,260,264,698 |  |
| needle:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (spine_02) | depth 8 mm | 28 | 142,146,150-200 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (shinR) | depth 10 mm | 21 | 110,126,136,144,154,162,172,188,208,218,… |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (tail_06) | depth 13 mm | 12 | 36-40,100,308-310,314-318,324-326,622 |  |
| poke:rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (thighL/tail_05) | depth 17 mm | 1 | 94.4 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (spine_01/head) | depth 16 mm | 3 | 36,292,332 |  |
| rat_sunk | high | rat:scallion_cut | obj:dish_whites |  / fill | depth 17 mm | 1 | 334 |  |
| rat_prop | high | obj:plate_egg | rat:chef | plate_egg / chef (spine_02) | depth 16 mm | 1 | 434 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_quartered_1_2 | depth 13 mm | 10 | 312,326-342 |  |
| needle:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (tail_02) | depth 6 mm | 31 | 140-200 |  |
| needle:rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (tail_14) | depth 11 mm | 16 | 140-142,146,156,160,164,170-176,184,188-… |  |
| rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (spine_01) | depth 16 mm | 1 | 28 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (chest) | depth 15 mm | 3 | 434-438 |  |
| rat_prop | high | prop:stand_chef | rat:chef | stand_chef_merged_MAT_atlas_2 / chef (spine_01) | depth 16 mm | 1 | 454 |  |
| rat_prop | high | obj:noodles | rat:peeler_1 | noodles / peeler_1 (shoulderR) | depth 16 mm | 1 | 326 |  |
| rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (upper_armL/thighR) | depth 15 mm | 3 | 96-98,328 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (head) | depth 15 mm | 2 | 380,386 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (shinL) | depth 14 mm | 6 | 2,108,194-196,224,236 |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter / peeler_1 (upper_armR) | depth 12 mm | 12 | 10,154,234-236,338,398,482,490,574,616,6… |  |
| poke:rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (tail_14) | depth 11 mm | 15 | 109,111.5,116.4-119.5,124.4-127.5,131.4-… |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (thighR) | depth 10 mm | 17 | 104,414,446-448,454,468,486,492,498,502,… |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / spider_basket | depth 13 mm | 8 | 340-342,346-348,354,358-362 |  |
| rat_prop | high | prop:prop_crock | rat:scorer | prop_crock_merged_MAT_atlas_2 / scorer (thighL) | depth 15 mm | 3 | 314-318 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (ear_01R) | depth 15 mm | 1 | 178 |  |
| rat_sunk | high | rat:taster | obj:oil_dish |  | depth 15 mm | 1 | 436 |  |
| poke:rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (thighL) | depth 15 mm | 2 | 47.4-48 |  |
| rat_sunk | high | rat:cracker_1 | prop:prop_serving_plate |  / prop_serving_plate_merged_MAT_atlas_2 | depth 15 mm | 1 | 430 |  |
| needle:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 31 | 560-620 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 11 mm | 12 | 382-384,394,402-404,422-428,432-434,452 |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (toeR) | depth 12 mm | 9 | 50.5,95,97.5,108.4-111.5,125-126.5 |  |
| rat_prop | high | obj:bowl_3 | rat:seasoner | bowl_3 / seasoner (ear_01L) | depth 15 mm | 1 | 686 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (forearmR) | depth 14 mm | 2 | 60,66 |  |
| rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (head) | depth 14 mm | 2 | 86-88 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (spine_02) | depth 15 mm | 1 | 340 |  |
| rat_prop | high | prop:stand_blancher | rat:plater | stand_blancher_body / plater (thighR) | depth 15 mm | 1 | 564 |  |
| rat_rat | high | rat:porter_b | rat:seasoner | porter_b / seasoner (thighL/head) | depth 15 mm | 1 | 660 |  |
| rat_rat | high | rat:cracker_1 | rat:plater | cracker_1 / plater (ear_01R/thighL) | depth 14 mm | 1 | 458 |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (thighR) | depth 11 mm | 12 | 2,182,186,190,224,228,432,598,602-604,63… |  |
| rat_prop | high | obj:brush | rat:scorer | brush / scorer (thighR) | depth 14 mm | 1 | 30 |  |
| rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (chest/ear_01R) | depth 14 mm | 1 | 32 |  |
| rat_prop | high | obj:compost | rat:blancher | compost_bowl / blancher (spine_02) | depth 13 mm | 4 | 126-128,168-170 |  |
| rat_prop | high | prop:prop_pepper | rat:plater | prop_pepper_merged_MAT_atlas_2 / plater (tail_12) | depth 13 mm | 4 | 500-502,562,574 |  |
| rat_rat | high | rat:blancher | rat:seasoner | blancher / seasoner (thighR/head) | depth 14 mm | 2 | 208,636 |  |
| rat_prop | high | obj:plate_egg | rat:porter_a | plate_egg / porter_a (spine_02) | depth 14 mm | 1 | 382 |  |
| rat_prop | high | prop:prop_pepper | rat:porter_a | prop_pepper_merged_MAT_atlas_2 / porter_a (chest) | depth 14 mm | 1 | 12 |  |
| held_vs_surface | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 14 mm | 1 | 618 |  |
| poke:rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_cracked / cracker_1 (forearmR) | depth 14 mm | 1 | 118.5 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_counter / spider_basket | depth 11 mm | 11 | 116,136-138,156,178-180,198,218-220,240,… |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (spine_02) | depth 11 mm | 9 | 350,370-372,406-414,420 |  |
| rat_prop | high | obj:oil_dish | rat:scallion_cut | oil_dish / scallion_cut (shinL) | depth 14 mm | 2 | 402-404 |  |
| rat_float | high | rat:chef | kitchen |  / kitchen_counter | gap 14 mm | 2 | 426,434 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 5 | 608-616 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01R) | depth 13 mm | 4 | 128-132,160 |  |
| rat_prop | high | prop:prop_candle | rat:porter_a | candle_wax / porter_a (spine_01) | depth 14 mm | 1 | 306 |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (hips/upper_armL) | depth 13 mm | 2 | 394,610 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_2 | cracker_1 / peeler_2 (spine_01/spine_02) | depth 14 mm | 1 | 336 |  |
| rat_sunk | high | rat:porter_b | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 14 mm | 1 | 370 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (hips) | depth 14 mm | 1 | 94.4 |  |
| rat_prop | high | prop:prop_wine | rat:chopper | prop_wine_merged_MAT_atlas_2 / chopper (spine_01) | depth 13 mm | 2 | 316,322 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 11 mm | 8 | 368,454,468,478,520,528,536,558 |  |
| held_vs_holder | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (spine_01) | depth 13 mm | 1 | 90 |  |
| rat_float | high | rat:taster | kitchen |  / kitchen_counter | gap 13 mm | 1 | 352 |  |
| rat_prop | high | obj:tomato_3 | rat:scorer | tom_quartered_2_1 / scorer (hips) | depth 13 mm | 2 | 310-312 |  |
| poke:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (shinL) | depth 10 mm | 9 | 108.4,117-119.5,124.4-125,131.4,136.5-13… |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 10 | 36-40,112,144,156,194,208,214,334 |  |
| rat_prop | high | prop:prop_garlic | rat:scallion_wash | prop_garlic_merged_FOOD_atlas_6 / scallion_wash (toeL) | depth 13 mm | 1 | 626 |  |
| rat_float | high | rat:scallion_cut | kitchen |  / kitchen_counter | gap 12 mm | 3 | 336,490-492 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (hips) | depth 13 mm | 2 | 374-376 |  |
| rat_prop | high | prop:stand_chef | rat:seasoner | stand_chef_merged_MAT_atlas_2 / seasoner (spine_02) | depth 13 mm | 2 | 436,440 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 12 mm | 2 | 192,274 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_b | egg_bowl / porter_b (head) | depth 12 mm | 2 | 320,334 |  |
| rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (shoulderR/head) | depth 13 mm | 1 | 46 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (ear_01R/hips) | depth 13 mm | 1 | 92 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (finger_1_02L) | depth 11 mm | 7 | 296,300,306-312,326 |  |
| rat_sunk | high | rat:seasoner | obj:egg_bowl |  / egg_bowl | depth 13 mm | 1 | 438 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (spine_01/upper_armR) | depth 12 mm | 2 | 342,360 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_quartered_2_1 / chopper (head) | depth 12 mm | 1 | 340 |  |
| rat_prop | high | obj:egg_4 | rat:porter_b | egg_whole / porter_b (tail_13) | depth 12 mm | 1 | 396 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (thighR) | depth 12 mm | 1 | 654 |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (head) | depth 9 mm | 10 | 218,226,232,246-248,260,278,286,660,698 |  |
| rat_prop | high | misc:letterboard | rat:peeler_2 | ? / peeler_2 (tail_14) | depth 10 mm | 8 | 584-598 |  |
| held_vs_surface | high | obj:carton | obj:ladle | carton / dyn_ladle_merged_MAT_atlas_2 | depth 12 mm | 1 | 26 |  |
| prop_prop | high | obj:egg_1 | obj:ladle | egg_whole / dyn_ladle_merged_MAT_atlas_2 | depth 12 mm | 1 | 26 |  |
| rat_sunk | high | rat:porter_a | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 1 | 412 |  |
| rat_rat | high | rat:chopper | rat:taster | chopper / taster (tail_08/hips) | depth 12 mm | 1 | 434 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (ear_01R) | depth 12 mm | 1 | 606 |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 11 mm | 4 | 28-34 |  |
| needle:rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (tail_10) | depth 9 mm | 10 | 566,570,574,578,582,608-614,618 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (thighR) | depth 11 mm | 5 | 464-466,480,502,556 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (shinL/hips) | depth 12 mm | 1 | 44 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 3 | 302-304,342 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (head) | depth 12 mm | 2 | 306-308 |  |
| rat_prop | high | obj:ice_bath | rat:blancher | prop_ice_bath_merged_MAT_atlas_2 / blancher (thighR) | depth 12 mm | 1 | 92 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_2 | bowl_3 / peeler_2 (shoulderR) | depth 12 mm | 2 | 618,622 |  |
| rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (head/finger_4_02R) | depth 12 mm | 1 | 86 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_quartered_3_1 / scorer (head) | depth 12 mm | 1 | 326 |  |
| held_vs_surface | high | kitchen | obj:ladle | kitchen_counter / dyn_ladle_merged_MAT_atlas_2 | depth 12 mm | 1 | 558 |  |
| rat_prop | high | obj:recipe_card | rat:peeler_1 | recipe_card / peeler_1 (spine_01) | depth 11 mm | 2 | 632-634 |  |
| rat_rat | high | rat:cracker_2 | rat:taster | cracker_2 / taster (upper_armR/ear_01R) | depth 12 mm | 1 | 114 |  |
| poke:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 17 | 116.4-119.5,124.4-125,127.5,131.4-137.5 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 5 | 104.5,117-118.5,136.5-137.5 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_b | noodle_cook / porter_b (tail_01/tail_11) | depth 11 mm | 1 | 8 |  |
| held_vs_surface | high | obj:carton | obj:knife | carton / dyn_knife_merged_MAT_atlas_2 | depth 11 mm | 1 | 316 |  |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (hips) | depth 11 mm | 1 | 338 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 8 mm | 12 | 0-22 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (spine_01) | depth 7 mm | 15 | 30,34,84,126,146,210,232,242,262,280,288… |  |
| rat_prop | high | obj:scallions | rat:scallion_cut | scal_whole_band / scallion_cut (spine_02) | depth 11 mm | 3 | 64-66,80 |  |
| rat_prop | high | prop:prop_mug | rat:porter_a | prop_mug_merged_MAT_atlas_2 / porter_a (spine_01) | depth 11 mm | 2 | 2,298 |  |
| poke:prop_prop | high | kitchen | obj:plating_spider | kitchen_counter / spider_basket | depth 11 mm | 2 | 101.4-102 |  |
| poke:rat_prop | high | obj:compost | rat:blancher | compost_bowl / blancher (spine_02) | depth 11 mm | 2 | 126.5-127.5 |  |
| needle:rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (spine_02) | depth 11 mm | 1 | 350 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 11 mm | 2 | 266-268 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:chopper | prop_fruit_bowl_merged_MAT_atlas_2 / chopper (spine_02) | depth 11 mm | 1 | 324 |  |
| rat_sunk | high | rat:blancher | obj:knife |  / dyn_knife_merged_MAT_atlas_2 | depth 11 mm | 1 | 60 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_serving_plate | tom_quartered_2_2 / prop_serving_plate_merged_MAT_atlas_2 | depth 11 mm | 1 | 342 |  |
| prop_prop | high | kitchen | obj:egg_4 | kitchen_cabinets / egg_whole | depth 11 mm | 1 | 28 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 12 | 0-22 |  |
| rat_prop | high | prop:prop_serving_plate | rat:porter_a | prop_serving_plate_merged_MAT_atlas_2 / porter_a (footL) | depth 9 mm | 6 | 386,584-586,590,594-596 |  |
| rat_prop | high | prop:stand_chef | rat:noodle_cook | stand_chef_merged_MAT_atlas_2 / noodle_cook (head) | depth 11 mm | 1 | 612 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (footR) | depth 10 mm | 3 | 24,42,106 |  |
| rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (finger_2_02L/thighR) | depth 11 mm | 1 | 94 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (tail_01) | depth 10 mm | 3 | 446-450 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (thighR) | depth 9 mm | 7 | 340,354-358,364,386,396 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged_MAT_atlas_2 / porter_a (spine_02) | depth 11 mm | 1 | 380 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (upper_armR) | depth 10 mm | 4 | 324-330 |  |
| rat_prop | high | obj:dish_greens | rat:porter_a | dish_greens / porter_a (toeR) | depth 11 mm | 1 | 402 |  |
| rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (head) | depth 10 mm | 1 | 106 |  |
| held_vs_surface | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_FOOD_atlas_6 | depth 10 mm | 1 | 170 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_blanched_skin / peeler_2 (head) | depth 10 mm | 1 | 262 |  |
| rat_float | high | rat:chopper | kitchen |  / kitchen_counter | gap 10 mm | 1 | 306 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 12 | 0-22 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (ear_01L) | depth 10 mm | 2 | 36-38 |  |
| held_vs_surface | high | obj:noodles | obj:tomato_1 | noodles / tom_whole_skin | depth 10 mm | 1 | 6 |  |
| rat_rat | high | rat:peeler_1 | rat:plater | peeler_1 / plater (head/thighR) | depth 10 mm | 1 | 430 |  |
| rat_prop | high | prop:stand_porters_group | rat:peeler_1 | stand_porter_a_merged_MAT_atlas_2 / peeler_1 (head) | depth 10 mm | 1 | 608 |  |
| rat_prop | high | obj:bowl_1 | rat:blancher | bowl_1 / blancher (ear_01L) | depth 10 mm | 1 | 630 |  |
| prop_prop | high | kitchen | obj:egg_3 | kitchen_cabinets / egg_whole | depth 10 mm | 1 | 28 |  |
| rat_float | high | rat:cracker_1 | kitchen |  / kitchen_counter | gap 10 mm | 1 | 428 |  |
| held_vs_surface | high | kitchen | obj:bowl_1 | kitchen_cabinets / bowl_1 | depth 10 mm | 1 | 632 |  |
| rat_prop | high | obj:towel | rat:scallion_wash | towel / scallion_wash (thighL) | depth 10 mm | 1 | 94 |  |
| rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (head) | depth 9 mm | 4 | 28,34,40,44 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (thighL) | depth 10 mm | 1 | 312 |  |
| rat_prop | high | prop:stand_reader | rat:blancher | stand_reader_merged_MAT_atlas_2 / blancher (shinR) | depth 10 mm | 1 | 684 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_a | prop_garlic_merged_FOOD_atlas_6 / porter_a (shinR) | depth 9 mm | 2 | 302,622 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (head) | depth 9 mm | 2 | 0,94 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (finger_1_02L) | depth 8 mm | 5 | 14-16,300,336-338 |  |
| rat_prop | high | prop:prop_mug | rat:noodle_cook | prop_mug_merged_MAT_atlas_2 / noodle_cook (chest) | depth 10 mm | 1 | 82 |  |
| rat_prop | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (toeR) | depth 9 mm | 1 | 332 |  |
| rat_prop | high | misc:letterboard | rat:plater | ? / plater (ear_01L) | depth 9 mm | 1 | 530 |  |
| rat_prop | high | obj:sponge | rat:plater | dyn_sponge_merged_MAT_atlas_2 / plater (thighR) | depth 9 mm | 3 | 432,472-474 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 9 mm | 2 | 266-268 |  |
| prop_prop | high | kitchen | obj:egg_1 | kitchen_cabinets / egg_whole | depth 9 mm | 1 | 28 |  |
| rat_prop | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (thighR) | depth 9 mm | 1 | 38 |  |
| held_vs_holder | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (forearmR) | depth 9 mm | 1 | 336 |  |
| rat_prop | high | obj:wok_eggs | rat:scallion_cut | scrambled_egg / scallion_cut (thighL) | depth 9 mm | 1 | 386 |  |
| rat_prop | high | prop:prop_mug | rat:scallion_wash | prop_mug_merged_MAT_atlas_2 / scallion_wash (chest) | depth 9 mm | 1 | 628 |  |
| poke:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (footL) | depth 8 mm | 6 | 47.4-49.5,110.5,116.4-117 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01R) | depth 9 mm | 2 | 88-90 |  |
| poke:rat_prop | high | obj:towel | rat:scallion_wash | towel / scallion_wash (tail_07) | depth 9 mm | 1 | 94.4 |  |
| poke:rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 9 mm | 1 | 116.4 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 9 mm | 2 | 26-28 |  |
| poke:rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (tail_05) | depth 9 mm | 1 | 108.4 |  |
| held_vs_surface | high | kitchen | obj:carton | kitchen_cabinets / carton | depth 9 mm | 1 | 28 |  |
| rat_rat | high | rat:blancher | rat:scorer | blancher / scorer (head/tail_01) | depth 9 mm | 1 | 60 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (tail_06) | depth 8 mm | 3 | 226,230-232 |  |
| rat_prop | high | obj:wok | rat:plater | prop_wok_merged_MAT_atlas_2 / plater (tail_02) | depth 9 mm | 2 | 522,538 |  |
| poke:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (footL) | depth 9 mm | 2 | 47.4,50.5 |  |
| rat_prop | high | obj:pot | rat:peeler_1 | prop_pot_merged_MAT_atlas_2 / peeler_1 (chest) | depth 9 mm | 1 | 74 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_a | stand_porter_a_merged_MAT_atlas_2 / porter_a (head) | depth 9 mm | 1 | 408 |  |
| poke:rat_prop | high | misc:posters | rat:seasoner | ? / seasoner (ear_01L) | depth 9 mm | 1 | 110.5 |  |
| held_vs_holder | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (upper_armR) | depth 8 mm | 4 | 84-90 |  |
| poke:rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (tail_14) | depth 5 mm | 12 | 47.4-48,50.5,94.4-95,101.4-102,104.5,117… |  |
| poke:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_05) | depth 7 mm | 5 | 96.5-97.5,108.4,124.4,134 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (tail_04/footR) | depth 9 mm | 1 | 28 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_peeling_skin / peeler_1 (head) | depth 9 mm | 1 | 226 |  |
| poke:rat_prop | high | obj:carton | rat:porter_a | carton / porter_a (forearmR) | depth 8 mm | 4 | 95,101.4,104.5,135 |  |
| rat_prop | high | obj:compost | rat:cracker_1 | compost_bowl / cracker_1 (head) | depth 9 mm | 1 | 124 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_b | peeler_2 / porter_b (upper_armR/thighL) | depth 9 mm | 1 | 662 |  |
| rat_prop | high | prop:prop_candle | rat:noodle_cook | candle_wax / noodle_cook (spine_01) | depth 8 mm | 1 | 86 |  |
| rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (upper_armL/spine_02) | depth 8 mm | 1 | 330 |  |
| rat_prop | high | obj:egg_3 | rat:porter_b | egg_whole / porter_b (tail_11) | depth 8 mm | 1 | 396 |  |
| rat_prop | high | prop:prop_mug | rat:peeler_2 | prop_mug_merged_MAT_atlas_2 / peeler_2 (hips) | depth 8 mm | 1 | 622 |  |
| rat_prop | high | misc:posters | rat:porter_a | ? / porter_a (ear_01L) | depth 8 mm | 2 | 294,314 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_25 / peeler_1 (head) | depth 8 mm | 2 | 266-268 |  |
| rat_prop | high | misc:letterboard | rat:porter_a | ? / porter_a (tail_11) | depth 8 mm | 1 | 600 |  |
| held_vs_surface | high | obj:carton | obj:pot | carton / prop_pot_merged_MAT_atlas_2 | depth 8 mm | 1 | 400 |  |
| held_vs_holder | high | obj:ladle | rat:plater | dyn_ladle_merged_MAT_atlas_2 / plater (head) | depth 7 mm | 5 | 522,530,534-536,560 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (tail_01) | depth 6 mm | 7 | 350,354,358,368,426,432-434 |  |
| poke:rat_rat | high | rat:chopper | rat:cracker_1 | chopper / cracker_1 (shinL/shinR) | depth 8 mm | 1 | 125 |  |
| rat_prop | high | prop:stand_ladle | rat:plater | stand_ladle_body / plater (head) | depth 8 mm | 2 | 522,542 |  |
| rat_prop | high | prop:stand_porters_group | rat:plater | stand_porter_b_merged_MAT_atlas_2 / plater (tail_05) | depth 8 mm | 1 | 486 |  |
| rat_prop | high | obj:dish_greens | rat:seasoner | dish_greens / seasoner (tail_01) | depth 8 mm | 1 | 510 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (shoulderL) | depth 8 mm | 1 | 111.5 |  |
| rat_prop | high | obj:carton | rat:porter_a | carton / porter_a (forearmL) | depth 7 mm | 3 | 54,74,108 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 11 | 318-338 |  |
| rat_prop | high | prop:prop_mug | rat:scallion_cut | prop_mug_merged_MAT_atlas_2 / scallion_cut (shinL) | depth 8 mm | 1 | 680 |  |
| rat_prop | high | prop:prop_mug | rat:scorer | prop_mug_merged_MAT_atlas_2 / scorer (neck) | depth 8 mm | 1 | 46 |  |
| rat_rat | high | rat:blancher | rat:peeler_1 | blancher / peeler_1 (thighR/tail_03) | depth 8 mm | 1 | 632 |  |
| poke:held_vs_surface | high | obj:carton | obj:egg_1 | carton / egg_whole | depth 8 mm | 1 | 48 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (toeR) | depth 7 mm | 3 | 126-128,212 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 1 | 24 |  |
| held_vs_surface | high | obj:spider | obj:tomato_2 | spider_basket / tom_scored_skin | depth 8 mm | 1 | 168 |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 7 mm | 3 | 342,350,354 |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (forearmL) | depth 7 mm | 2 | 338,348 |  |
| rat_prop | high | prop:prop_cookbooks | rat:porter_b | prop_cookbooks_merged_MAT_atlas_2 / porter_b (finger_4_02L) | depth 7 mm | 1 | 14 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (thighL) | depth 7 mm | 1 | 614 |  |
| held_vs_surface | high | obj:carton | obj:egg_1 | carton / egg_whole | depth 7 mm | 1 | 48 |  |
| rat_prop | high | obj:recipe_card | rat:blancher | recipe_card / blancher (spine_01) | depth 7 mm | 1 | 686 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 7 mm | 2 | 182-184 |  |
| rat_prop | high | prop:prop_letterboard | rat:scorer | prop_letterboard_merged_MAT_atlas_2 / scorer (upper_armL) | depth 7 mm | 1 | 38 |  |
| held_vs_surface | high | misc:posters | obj:ladle | ? / dyn_ladle_merged_MAT_atlas_2 | depth 7 mm | 1 | 530 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (toeR) | depth 6 mm | 4 | 48,108.4-109,135 |  |
| poke:rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (toeR) | depth 7 mm | 1 | 127.5 |  |
| rat_prop | high | prop:prop_oil | rat:blancher | prop_oil_merged_MAT_atlas_2 / blancher (spine_02) | depth 7 mm | 2 | 8,160 |  |
| rat_prop | high | obj:wok_eggs | rat:taster | scrambled_egg / taster (forearmR) | depth 7 mm | 2 | 384,426 |  |
| poke:rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (footL) | depth 7 mm | 2 | 47.4,50.5 |  |
| rat_rat | high | rat:chopper | rat:cracker_1 | chopper / cracker_1 (head/shinL) | depth 7 mm | 1 | 72 |  |
| poke:prop_prop | high | kitchen | obj:tomato_1 | kitchen_counter / tom_scored_skin | depth 7 mm | 1 | 135 |  |
| rat_prop | high | kitchen | rat:chef | kitchen_cabinets / chef (thighR) | depth 7 mm | 2 | 454-456 |  |
| rat_prop | high | obj:bowl_1 | rat:seasoner | bowl_1 / seasoner (thighL) | depth 7 mm | 1 | 106 |  |
| poke:rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 7 mm | 1 | 132 |  |
| needle:rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (tail_10) | depth 5 mm | 6 | 562,574,580,588,600,604 |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (tail_01) | depth 7 mm | 1 | 456 |  |
| rat_prop | high | prop:prop_wine | rat:porter_b | prop_wine_merged_MAT_atlas_2 / porter_b (spine_01) | depth 7 mm | 1 | 400 |  |
| needle:rat_rat | high | rat:blancher | rat:plater | blancher / plater (shinR/tail_13) | depth 7 mm | 1 | 152 |  |
| rat_prop | high | obj:salt | rat:taster | prop_salt_merged_FOOD_atlas_6 / taster (spine_01) | depth 7 mm | 1 | 186 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:porter_b | prop_scallion_dishes_merged_MAT_atlas_2 / porter_b (forearmR) | depth 6 mm | 4 | 664,676,682,692 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (toeR) | depth 6 mm | 3 | 70,390,464 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeling_skin / peeler_2 (tail_03) | depth 6 mm | 2 | 184,192 |  |
| held_vs_surface | high | obj:pot | prop:stand_porters_group | prop_pot_merged_MAT_atlas_2 / stand_porter_a_merged_MAT_atlas_2 | depth 6 mm | 1 | 66 |  |
| held_vs_holder | high | obj:plating_spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 5 mm | 4 | 466-472 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 6 mm | 2 | 90-92 |  |
| rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (tail_02) | depth 6 mm | 1 | 38 |  |
| rat_rat | high | rat:cracker_1 | rat:scorer | cracker_1 / scorer (tail_08/thighR) | depth 6 mm | 1 | 48 |  |
| rat_prop | high | obj:sponge | rat:blancher | dyn_sponge_merged_MAT_atlas_2 / blancher (thighL) | depth 6 mm | 1 | 64 |  |
| rat_prop | high | obj:dish_whites | rat:plater | dish_whites / plater (tail_14) | depth 6 mm | 1 | 494 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:scorer | cracker_1 / scorer (tail_08/thighR) | depth 6 mm | 1 | 48 |  |
| rat_prop | high | prop:prop_garlic | rat:scorer | prop_garlic_merged_FOOD_atlas_6 / scorer (thighR) | depth 6 mm | 2 | 570,620 |  |
| rat_prop | high | prop:prop_bowls | rat:plater | prop_bowls_merged_MAT_atlas_2 / plater (finger_2_02L) | depth 6 mm | 1 | 564 |  |
| rat_prop | high | obj:egg_4 | rat:noodle_cook | egg_whole / noodle_cook (thighL) | depth 6 mm | 1 | 610 |  |
| held_vs_surface | high | obj:bowl_1 | obj:dish_greens | bowl_1 / dish_greens | depth 6 mm | 1 | 502 |  |
| needle:held_vs_holder | high | obj:ladle | rat:plater | dyn_ladle_merged_MAT_atlas_2 / plater (head) | depth 6 mm | 1 | 560 |  |
| poke:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 4 | 47.4-50.5 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 3 | 264-268 |  |
| held_vs_holder | high | obj:plating_spider | rat:noodle_cook | dyn_spider_merged_MAT_atlas_2 / noodle_cook (head) | depth 6 mm | 1 | 356 |  |
| rat_prop | high | obj:dish_whites | rat:porter_a | dish_whites / porter_a (hips) | depth 6 mm | 1 | 394 |  |
| rat_prop | high | prop:prop_serving_plate | rat:scallion_cut | prop_serving_plate_merged_MAT_atlas_2 / scallion_cut (tail_10) | depth 6 mm | 1 | 400 |  |
| poke:rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (footL) | depth 6 mm | 1 | 47.4 |  |
| poke:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 5 mm | 3 | 103.5,116.4,126.5 |  |
| held_vs_surface | high | obj:knife | prop:prop_fruit_bowl | dyn_knife_merged_MAT_atlas_2 / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 6 mm | 1 | 324 |  |
| poke:rat_prop | high | prop:prop_bowls | rat:blancher | prop_bowls_merged_MAT_atlas_2 / blancher (tail_14) | depth 6 mm | 1 | 110.5 |  |
| rat_rat | high | rat:plater | rat:porter_b | plater / porter_b (toeR/thighR) | depth 6 mm | 1 | 26 |  |
| rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (tail_11) | depth 6 mm | 1 | 66 |  |
| rat_prop | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (head) | depth 5 mm | 2 | 420,514 |  |
| rat_prop | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (thighR) | depth 6 mm | 1 | 38 |  |
| rat_prop | high | prop:prop_board | rat:peeler_1 | prop_board_merged_MAT_atlas_2 / peeler_1 (toeL) | depth 6 mm | 1 | 598 |  |
| needle:rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (handR) | depth 6 mm | 1 | 350 |  |
| poke:rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (forearmL) | depth 5 mm | 3 | 127.5,131.4-132 |  |
| prop_prop | high | obj:plating_spider | obj:tomato_2 | dyn_spider_merged_MAT_atlas_2 / tom_scored_skin | depth 5 mm | 2 | 186,190 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_board | tom_quartered_0_1 / prop_board_merged_MAT_atlas_2 | depth 6 mm | 1 | 342 |  |
| rat_prop | high | prop:prop_letterboard | rat:peeler_2 | prop_letterboard_merged_MAT_atlas_2 / peeler_2 (shinR) | depth 6 mm | 1 | 598 |  |
| poke:held_vs_surface | high | obj:spider | obj:tomato_1 | spider_basket / tom_scored_calyx | depth 6 mm | 1 | 126.5 |  |
| held_vs_surface | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 3 | 68,406,416 |  |
| held_vs_surface | high | misc:posters | obj:pot | ? / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 1 | 90 |  |
| poke:rat_rat | high | rat:blancher | rat:taster | blancher / taster (thighR/spine_02) | depth 5 mm | 1 | 131.4 |  |
| held_vs_holder | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 5 mm | 3 | 456-460 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (toeR) | depth 5 mm | 2 | 48,96 |  |
| rat_prop | high | prop:prop_serving_plate | rat:cracker_1 | prop_serving_plate_merged_MAT_atlas_2 / cracker_1 (toeR) | depth 5 mm | 1 | 402 |  |
| rat_prop | high | obj:wok_spoon | rat:seasoner | spoon / seasoner (forearmR) | depth 5 mm | 1 | 570 |  |
| rat_prop | high | prop:prop_dish_rack | rat:noodle_cook | prop_dish_rack_merged_MAT_atlas_2 / noodle_cook (upper_armR) | depth 5 mm | 1 | 66 |  |
| rat_prop | high | obj:pot | rat:scorer | prop_pot_merged_MAT_atlas_2 / scorer (hips) | depth 5 mm | 1 | 82 |  |
| rat_prop | high | obj:salt | rat:peeler_1 | prop_salt_merged_MAT_atlas_2 / peeler_1 (upper_armR) | depth 5 mm | 1 | 172 |  |
| prop_prop | high | obj:carton | obj:tomato_1 | carton / tom_halved_0_2 | depth 5 mm | 1 | 322 |  |
| held_vs_surface | high | obj:egg_bowl | obj:wok | egg_bowl / prop_wok_merged_MAT_atlas_2 | depth 5 mm | 1 | 354 |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged_MAT_atlas_2 / porter_a (head) | depth 5 mm | 1 | 626 |  |
| rat_prop | high | obj:spider | rat:porter_b | dyn_spider_merged_MAT_atlas_2 / porter_b (shoulderR) | depth 5 mm | 1 | 12 |  |
| rat_prop | high | prop:prop_cookbooks | rat:porter_a | prop_cookbooks_merged_MAT_atlas_2 / porter_a (thighR) | depth 5 mm | 1 | 22 |  |
| rat_rat | high | rat:cracker_1 | rat:noodle_cook | cracker_1 / noodle_cook (footL/tail_05) | depth 5 mm | 1 | 16 |  |
| held_vs_surface | high | obj:skins_2 | obj:tomato_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / tom_peeling_skin | depth 5 mm | 1 | 226 |  |
| rat_prop | high | prop:stand_chef | rat:porter_a | stand_chef_merged_MAT_atlas_2 / porter_a (shinL) | depth 5 mm | 1 | 382 |  |
| held_vs_surface | high | kitchen | obj:bowl_3 | kitchen_cabinets / bowl_3 | depth 5 mm | 1 | 686 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (toeR) | depth 5 mm | 1 | 48 |  |
| rat_rat | high | rat:plater | rat:scallion_cut | plater / scallion_cut (tail_07/footL) | depth 5 mm | 1 | 436 |  |
| rat_prop | high | prop:prop_mug | rat:peeler_1 | prop_mug_merged_MAT_atlas_2 / peeler_1 (shinR) | depth 5 mm | 1 | 596 |  |
| needle:rat_prop | high | misc:posters | rat:seasoner | ? / seasoner (ear_01L) | depth 5 mm | 1 | 162 |  |
| rat_rat | high | rat:peeler_2 | rat:scallion_cut | peeler_2 / scallion_cut (thighL/finger_4_02R) | depth 5 mm | 1 | 388 |  |
| rat_prop | high | obj:ice_bath | rat:plater | prop_ice_bath_merged_MAT_atlas_2 / plater (spine_01) | depth 5 mm | 1 | 516 |  |
| poke:rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (tail_07) | depth 5 mm | 1 | 47.4 |  |
| poke:held_vs_surface | high | obj:pot | obj:salt | prop_pot_merged_MAT_atlas_2 / prop_salt_merged_FOOD_atlas_6 | depth 5 mm | 1 | 94.4 |  |
| needle:held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / spider_basket | depth 5 mm | 1 | 350 |  |
| rat_prop | high | obj:pot | rat:plater | prop_pot_merged_MAT_atlas_2 / plater (tail_14) | depth 4 mm | 2 | 278,474 |  |
| rat_prop | high | obj:spider | rat:porter_a | dyn_spider_merged_MAT_atlas_2 / porter_a (hips) | depth 5 mm | 1 | 28 |  |
| rat_prop | high | obj:egg_2 | rat:scorer | egg_cracked / scorer (tail_10) | depth 5 mm | 1 | 310 |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (head/head) | depth 5 mm | 1 | 74 |  |
| held_vs_surface | high | obj:pot | obj:salt | prop_pot_merged_MAT_atlas_2 / prop_salt_merged_FOOD_atlas_6 | depth 5 mm | 1 | 94 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_board | tom_quartered_0_1 / prop_board_merged_MAT_atlas_2 | depth 5 mm | 1 | 342 |  |
| held_vs_surface | high | obj:compost | prop:prop_garlic | compost_bowl / prop_garlic_merged_FOOD_atlas_6 | depth 5 mm | 1 | 608 |  |
| rat_prop | high | obj:recipe_card | rat:chopper | recipe_card / chopper (shinR) | depth 5 mm | 1 | 660 |  |
| poke:rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (tail_03/thighL) | depth 5 mm | 1 | 125 |  |
| poke:rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (forearmL) | depth 5 mm | 1 | 136.5 |  |
| needle:rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (footL) | depth 5 mm | 1 | 350 |  |
| rat_prop | high | obj:egg_1 | rat:blancher | egg_cracked / blancher (tail_14) | depth 4 mm | 1 | 168 |  |
| rat_prop | high | obj:egg_1 | rat:scorer | egg_cracked / scorer (tail_08) | depth 4 mm | 1 | 310 |  |
| rat_prop | high | obj:compost | rat:porter_b | compost_bowl / porter_b (tail_14) | depth 4 mm | 1 | 396 |  |
| rat_prop | high | obj:dish_whites | rat:seasoner | dish_whites / seasoner (forearmR) | depth 4 mm | 1 | 438 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (thighR) | depth 4 mm | 1 | 680 |  |
| poke:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (upper_armR) | depth 4 mm | 1 | 133 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (forearmL) | depth 4 mm | 1 | 316 |  |
| rat_prop | high | obj:dish_greens | rat:peeler_1 | dish_greens / peeler_1 (shinR) | depth 4 mm | 1 | 602 |  |
| poke:held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 4 mm | 1 | 49.5 |  |
| needle:rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (tail_14) | depth 4 mm | 1 | 564 |  |
| prop_prop | high | obj:noodles | prop:prop_dish_rack | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_dish_rack_merged_MAT_atlas_2 | depth 4 mm | 1 | 410 |  |
| rat_prop | high | obj:tasting_spoon | rat:plater | tasting_spoon / plater (shinL) | depth 4 mm | 1 | 520 |  |
| rat_prop | high | prop:prop_candle | rat:scallion_cut | candle_wax / scallion_cut (shoulderL) | depth 4 mm | 1 | 686 |  |
| poke:rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (tail_03) | depth 4 mm | 1 | 47.4 |  |
| rat_prop | high | obj:egg_4 | rat:scorer | egg_cracked / scorer (tail_13) | depth 4 mm | 1 | 306 |  |
| rat_prop | high | obj:dish_whites | rat:taster | dish_whites / taster (tail_14) | depth 4 mm | 1 | 424 |  |
| rat_prop | high | obj:recipe_card | rat:porter_b | recipe_card / porter_b (hips) | depth 4 mm | 1 | 296 |  |
| rat_prop | high | prop:prop_crock | rat:porter_b | prop_crock_merged_MAT_atlas_2 / porter_b (footR) | depth 4 mm | 1 | 398 |  |
| poke:rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (footL) | depth 4 mm | 1 | 104.5 |  |
| no_support | high | rat:noodle_cook |  |  |  | 6 | 92-102 |  |
| poke:no_support | high | rat:noodle_cook |  |  |  | 6 | 94.4-97.5,101.4-102 |  |
| no_support | high | rat:blancher |  |  |  | 2 | 72-74 |  |
| no_support | high | rat:seasoner |  |  |  | 2 | 434,442 |  |
| no_support | high | rat:porter_a |  |  |  | 1 | 10 |  |
| teleport | high | obj:scallions |  |  | dist 0.0787 m | 1 | 48 |  |
| rat_stacked | high | rat:taster | rat:cracker_1 |  | dist 0.033 m | 1 | 354 |  |
| held_vs_surface | verify | kitchen | obj:pot | kitchen_wall / prop_pot_merged_MAT_atlas_2 | depth 16 mm | 6 | 92-102 |  |
| rat_overlap | high | rat:blancher | rat:peeler_2 |  | dist 0.0355 m | 1 | 14 |  |
| rat_overlap | high | rat:cracker_1 | rat:peeler_2 |  | dist 0.0091 m | 1 | 336 |  |
| rat_overlap | high | rat:porter_a | rat:porter_b |  | dist 0.0341 m | 1 | 368 |  |
| rat_overlap | high | rat:scallion_cut | rat:porter_a |  | dist 0.0349 m | 1 | 394 |  |
| rat_overlap | high | rat:chef | rat:cracker_1 |  | dist 0.008 m | 1 | 434 |  |
| prop_prop | verify | kitchen | obj:plating_spider | kitchen_wall / dyn_spider_merged_MAT_atlas_2 | depth 11 mm | 2 | 100-102 |  |
| audit_stale_skin | high | rat:noodle_cook |  |  | dist 0.0289 m | 6 | 92-102 |  |
| poke:audit_stale_skin | high | rat:noodle_cook |  |  | dist 0.028 m | 6 | 94.4-97.5,101.4-102 |  |
| audit_stale_skin | high | rat:porter_a |  |  | dist 0.0505 m | 2 | 8-10 |  |
| audit_stale_skin | high | rat:blancher |  |  | dist 0.023 m | 2 | 72-74 |  |
| audit_stale_skin | high | rat:seasoner |  |  | dist 0.0586 m | 2 | 434,442 |  |
| audit_stale_skin | high | rat:peeler_2 |  |  | dist 0.0529 m | 1 | 188 |  |

## Allowlisted
- prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (188)
- needle:prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (62)
- prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (171)
- needle:prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (244)
- prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (230)
- needle:prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (93)
- needle:prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (171)
- prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (188)
- prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (188)
- needle:prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (62)
- needle:prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (62)
- needle:prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- rat_prop obj:bowl_3 / rat:plater: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (171)
- needle:prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (171)
- needle:prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (171)
- prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (171)
- needle:prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- needle:prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- needle:held_vs_surface obj:plating_spider / obj:pot: §gate (b): authored hand/tool contact only: tool tip in its vessel (30)
- prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (171)
- needle:prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (171)
- prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (257)
- prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (244)
- prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (230)
- needle:prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (93)
- needle:prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (93)
- needle:prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- needle:prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (171)
- needle:prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- rat_prop obj:spider / rat:plater: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (171)
- prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (230)
- rat_prop obj:dish_whites / rat:chef: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (14)
- needle:prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- needle:prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (225)
- needle:prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (171)
- needle:prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (62)
- poke:prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (27)
- prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (33)
- held_vs_holder obj:dish_greens / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- rat_prop obj:oil_dish / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:oil_dish / rat:chef: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:rat_prop obj:tomato_1 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:bowl_1 / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
- poke:prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (14)
- held_vs_holder obj:bowl_1 / rat:scallion_wash: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (3)
- held_vs_surface obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- poke:held_vs_surface obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- needle:prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (31)
- rat_prop obj:egg_4 / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:egg_3 / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:egg_2 / rat:cracker_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- needle:rat_rat rat:chef / rat:taster: paw-to-paw contact (hand-up / crew grip) (2)
- held_vs_surface obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_holder obj:bowl_3 / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (4)
- held_vs_surface obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (2)
- rat_prop obj:carton / rat:chopper: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:bowl_1 / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:knife / rat:chopper: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (5)
- prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (5)
- rat_prop obj:egg_4 / rat:porter_b: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:egg_1 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (4)
- held_vs_holder obj:egg_2 / rat:cracker_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:prop_prop obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (3)
- held_vs_holder obj:spider / rat:blancher: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- held_vs_holder obj:ladle / rat:plater: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- held_vs_surface obj:dish_whites / obj:scallions: §gate (b): authored hand/tool contact only: food in its vessel (1)
- prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (3)
- poke:prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- rat_prop obj:skins_3 / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:wok_spoon / rat:chef: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:oil_dish / rat:taster: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:noodles / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_surface obj:plating_spider / obj:pot: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- prop_prop kitchen / obj:egg_1: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (53)
- prop_prop kitchen / obj:egg_2: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (53)
- prop_prop kitchen / obj:egg_3: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (53)
- prop_prop kitchen / obj:egg_4: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (53)
