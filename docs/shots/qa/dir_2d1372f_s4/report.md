# QA audit: dir_2d1372f_s4

- commit: `2d1372f HEAD`, quality=low, every 4 s over 0-720 s, cams default,counter; runtime 336 s
- **FAIL**: 436 open issue groups (rat_prop 154, rat_float 11, needle:rat_prop 22, poke:rat_prop 34, needle:prop_prop 5, needle:held_vs_surface 5, obj_float 3, poke:obj_float 2, rat_sunk 18, poke:held_vs_surface 6, poke:rat_sunk 3, held_vs_surface 27, poke:rat_float 2, rat_rat 40, needle:rat_rat 3, held_vs_holder 46, prop_prop 23, needle:held_vs_holder 3, poke:held_vs_holder 6, poke:rat_rat 7, poke:prop_prop 4, needle:obj_float 1, poke:no_support 1, no_support 2, rat_overlap 5, poke:audit_stale_skin 1, audit_stale_skin 2); 85 allowlisted
- **DONE gate: NOT MET**: 186 episode failures {"visible >= 10 mm":145,"float/sunk >= 10 mm":27,"prop inside furniture":14}, render 0, page errors 0, director warnings 0, pokes not reacting 0 (full list: [gate_failures.md](gate_failures.md))
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=140,350,560, 82 samples through the break (issues tagged scenario); pokes porter_bx1@47 cracker_2x1@94 platerx1@101 scallion_washx1@108 porter_ax1@116 scorerx1@124 cracker_1x4@131
- contact sheets: [default 0-672](sheet_default_01.jpg) · [counter 0-672](sheet_counter_01.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 376 (plus 179 hidden ones ≥ 1 cm, 724 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | needle:held_vs_surface | kitchen | obj:spider | 144-200 | 60 / 60 | 32 mm | default | kitchen_cabinets / spider_basket | [crop](episodes/01_needle-held_vs_surface_kitchen_obj-spider_t200.jpg) |
| 2 | rat_prop | obj:bowl_1 | rat:scallion_cut | 572-592 | 24 / 24 | 45 mm | default | bowl_1 / scallion_cut (tail_01) | [crop](episodes/02_rat_prop_obj-bowl_1_rat-scallion_cut_t588.jpg) |
| 3 | obj_float | obj:plate_egg |  | 440-716 | 280 / 280 | 12 mm | default |  | [crop](episodes/03_obj_float_obj-plate_egg__t716.jpg) |
| 4 | obj_float | obj:scallions |  | 48-60 | 16 / 16 | 46 mm | wide |  | [crop](episodes/04_obj_float_obj-scallions__t60.jpg) |
| 5 | poke:obj_float | obj:scallions |  | 47.4-50.5 | 16 / 7.1 | 46 mm | wide |  | [crop](episodes/05_poke-obj_float_obj-scallions__t50.5.jpg) |
| 6 | rat_float | rat:noodle_cook | kitchen | 292-332 | 44 / 44 | 27 mm | default |  / kitchen_cabinets | [crop](episodes/06_rat_float_rat-noodle_cook_kitchen_t332.jpg) |
| 7 | needle:rat_rat | rat:chef | rat:taster | 350-410 | 56 / 64 | 22 mm | default,wide | chef / taster (finger_4_02L/spine_02) | [crop](episodes/07_needle-rat_rat_rat-chef_rat-taster_t358.jpg) |
| 8 | rat_float | rat:noodle_cook | kitchen | 568-568 | 4 / 4 | 81 mm | default |  / kitchen_cabinets | [crop](episodes/08_rat_float_rat-noodle_cook_kitchen_t568.jpg) |
| 9 | needle:rat_prop | obj:egg_bowl | rat:taster | 350-410 | 48 / 64 | 22 mm | default | egg_bowl / taster (hips) | [crop](episodes/09_needle-rat_prop_obj-egg_bowl_rat-taster_t394.jpg) |
| 10 | needle:held_vs_holder | obj:egg_bowl | rat:chef | 350-410 | 60 / 64 | 20 mm | default | egg_bowl / chef (spine_02) | [crop](episodes/10_needle-held_vs_holder_obj-egg_bowl_rat-chef_t366.jpg) |
| 11 | rat_rat | rat:porter_a | rat:porter_b | 4-12 | 12 / 12 | 31 mm | default,wide | porter_a / porter_b (hips/tail_01) | [crop](episodes/11_rat_rat_rat-porter_a_rat-porter_b_t12.jpg) |
| 12 | rat_float | rat:scallion_wash | kitchen | 600-600 | 4 / 4 | 52 mm | wide |  / kitchen_cabinets | [crop](episodes/12_rat_float_rat-scallion_wash_kitchen_t600.jpg) |
| 13 | rat_sunk | rat:seasoner | prop:props_glass_merged | 684-684 | 4 / 4 | 51 mm | default,counter,wide |  / props_glass_merged | [crop](episodes/13_rat_sunk_rat-seasoner_prop-props_glass_merged_t684.jpg) |
| 14 | rat_sunk | rat:blancher | prop:props_glass_merged | 92-92 | 4 / 4 | 50 mm | default,wide |  / props_glass_merged | [crop](episodes/14_rat_sunk_rat-blancher_prop-props_glass_merged_t92.jpg) |
| 15 | rat_sunk | rat:peeler_2 | obj:tomato_1 | 184-184 | 4 / 4 | 50 mm | counter,wide |  / tom_peeling_skin | [crop](episodes/15_rat_sunk_rat-peeler_2_obj-tomato_1_t184.jpg) |
| 16 | needle:obj_float | obj:plate_egg |  | 560-620 | 64 / 64 | 12 mm | default |  | [crop](episodes/16_needle-obj_float_obj-plate_egg__t620.jpg) |
| 17 | rat_prop | obj:spider | rat:plater | 560-568 | 12 / 12 | 25 mm | default | spider_basket / plater (toeL) | [crop](episodes/17_rat_prop_obj-spider_rat-plater_t568.jpg) |
| 18 | rat_rat | rat:blancher | rat:noodle_cook | 0-8 | 8 / 12 | 28 mm | default,wide | blancher / noodle_cook (thighL/hips) | [crop](episodes/18_rat_rat_rat-blancher_rat-noodle_cook_t8.jpg) |
| 19 | rat_prop | obj:tasting_spoon | rat:cracker_1 | 388-432 | 16 / 48 | 19 mm | default,wide | tasting_spoon / cracker_1 (thighR) | [crop](episodes/19_rat_prop_obj-tasting_spoon_rat-cracker_1_t400.jpg) |
| 20 | rat_rat | rat:cracker_1 | rat:scallion_cut | 396-400 | 8 / 8 | 26 mm | default,wide | cracker_1 / scallion_cut (hips/thighL) | [crop](episodes/20_rat_rat_rat-cracker_1_rat-scallion_cut_t400.jpg) |
| 21 | rat_rat | rat:porter_a | rat:seasoner | 296-308 | 12 / 16 | 21 mm | default,counter,wide | porter_a / seasoner (thighR/spine_01) | [crop](episodes/21_rat_rat_rat-porter_a_rat-seasoner_t304.jpg) |
| 22 | rat_sunk | rat:porter_a | obj:bowl_3 | 392-392 | 4 / 4 | 36 mm | default,counter,wide |  | [crop](episodes/22_rat_sunk_rat-porter_a_obj-bowl_3_t392.jpg) |
| 23 | rat_prop | obj:bowl_3 | rat:plater | 440-440 | 4 / 4 | 36 mm | default,counter,wide | bowl_3 / plater (thighL) | [crop](episodes/23_rat_prop_obj-bowl_3_rat-plater_t440.jpg) |
| 24 | rat_sunk | rat:cracker_1 | obj:towel | 16-16 | 4 / 4 | 35 mm | wide |  | [crop](episodes/24_rat_sunk_rat-cracker_1_obj-towel_t16.jpg) |
| 25 | rat_rat | rat:seasoner | rat:taster | 436-440 | 8 / 8 | 24 mm | default,wide | seasoner / taster (thighL/thighR) | [crop](episodes/25_rat_rat_rat-seasoner_rat-taster_t436.jpg) |
| 26 | rat_sunk | rat:cracker_1 | obj:towel | 40-40 | 4 / 4 | 34 mm | wide |  | [crop](episodes/26_rat_sunk_rat-cracker_1_obj-towel_t40.jpg) |
| 27 | poke:rat_float | rat:blancher | kitchen | 96.5-97.5 | 8 / 5 | 24 mm | default,wide |  / kitchen_cabinets | [crop](episodes/27_poke-rat_float_rat-blancher_kitchen_t97.5.jpg) |
| 28 | rat_prop | obj:tasting_spoon | rat:taster | 524-564 | 16 / 44 | 17 mm | default | tasting_spoon / taster (hips) | [crop](episodes/28_rat_prop_obj-tasting_spoon_rat-taster_t564.jpg) |
| 29 | rat_prop | kitchen | rat:porter_b | 28-48 | 12 / 24 | 19 mm | default,wide | kitchen_cabinets / porter_b (thighR) | [crop](episodes/29_rat_prop_kitchen_rat-porter_b_t32.jpg) |
| 30 | held_vs_holder | obj:spider | rat:blancher | 112-260 | 100 / 152 | 6 mm | default,wide,counter | dyn_spider_merged_MAT_atlas_2 / blancher (head) |  |
| 31 | rat_sunk | rat:seasoner | prop:props_glass_merged | 484-484 | 4 / 4 | 31 mm | default |  / props_glass_merged | [crop](episodes/30_rat_sunk_rat-seasoner_prop-props_glass_merged_t484.jpg) |
| 32 | rat_prop | obj:oil_dish | rat:cracker_1 | 428-432 | 8 / 8 | 19 mm | default,wide | oil_dish / cracker_1 (thighR) | [crop](episodes/31_rat_prop_obj-oil_dish_rat-cracker_1_t432.jpg) |
| 33 | poke:prop_prop | kitchen | obj:plating_spider | 94.4-101.4 | 16 / 11 | 14 mm | default,wide | kitchen_wall / spider_basket | [crop](episodes/32_poke-prop_prop_kitchen_obj-plating_spider_t95.jpg) |
| 34 | rat_prop | obj:bowl_1 | rat:porter_a | 388-388 | 4 / 4 | 27 mm | default,counter,wide | bowl_1 / porter_a (hips) | [crop](episodes/33_rat_prop_obj-bowl_1_rat-porter_a_t388.jpg) |
| 35 | rat_rat | rat:seasoner | rat:taster | 172-172 | 4 / 4 | 26 mm | wide | seasoner / taster (spine_01/upper_armL) | [crop](episodes/34_rat_rat_rat-seasoner_rat-taster_t172.jpg) |
| 36 | rat_float | rat:porter_b | kitchen | 376-376 | 4 / 4 | 26 mm | default |  / kitchen_cabinets | [crop](episodes/35_rat_float_rat-porter_b_kitchen_t376.jpg) |
| 37 | rat_rat | rat:blancher | rat:porter_b | 32-32 | 4 / 4 | 26 mm | default,wide | blancher / porter_b (head/hips) | [crop](episodes/36_rat_rat_rat-blancher_rat-porter_b_t32.jpg) |
| 38 | rat_prop | obj:oil_dish | rat:chef | 428-432 | 4 / 8 | 26 mm | default | oil_dish / chef (shinR) | [crop](episodes/37_rat_prop_obj-oil_dish_rat-chef_t428.jpg) |
| 39 | needle:rat_prop | kitchen | rat:seasoner | 354-378 | 24 / 28 | 10 mm | default,counter,wide | kitchen_cabinets / seasoner (finger_4_02R) | [crop](episodes/38_needle-rat_prop_kitchen_rat-seasoner_t374.jpg) |
| 40 | rat_sunk | rat:seasoner | prop:props_glass_merged | 496-496 | 4 / 4 | 25 mm | default |  / props_glass_merged | [crop](episodes/39_rat_sunk_rat-seasoner_prop-props_glass_merged_t496.jpg) |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (head) | depth 33 mm | 36 | 12,28,48,108,152,176,184,192,224,232,284… |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 27 mm | 66 | 0-4,16,24,32,40,96-332 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (spine_01) | depth 22 mm | 79 | 0-48,56-72,84-96,108-124,136-164,308,452… |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | gap 81 mm | 14 | 8,104,292-332,568 |  |
| needle:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 31 mm | 20 | 140-200,560,588,600,616 |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_02) | depth 28 mm | 29 | 94.4-111.5,116.4-119.5,124.4-137.5 |  |
| needle:prop_prop | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 15 | 144-200 |  |
| needle:held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 32 mm | 15 | 144-200 |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 10 | 0-20,48-60 |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (thighR) | depth 38 mm | 8 | 120,128,136,296,320,328,532,600 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (tail_01) | depth 45 mm | 7 | 492,572-592 |  |
| poke:obj_float | high | obj:scallions |  |  | gap 46 mm | 4 | 47.4-50.5 |  |
| rat_sunk | high | rat:seasoner | prop:props_glass_merged |  / props_glass_merged | depth 51 mm | 3 | 484,496,684 |  |
| poke:held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets / prop_pot_merged_MAT_atlas_2 | depth 32 mm | 7 | 94.4-103.5 |  |
| rat_sunk | high | rat:cracker_1 | obj:towel |  | depth 35 mm | 2 | 16,40 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (hips) | depth 40 mm | 2 | 328,392 |  |
| poke:rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 35 mm | 2 | 103.5,126.5 |  |
| rat_prop | high | obj:spider | rat:plater | spider_basket / plater (toeL) | depth 25 mm | 28 | 4-44,52-76,84-92,100,108,504,560-568,620 |  |
| rat_sunk | high | rat:cracker_2 | obj:tomato_1 |  / tom_scored_skin | depth 35 mm | 1 | 68 |  |
| held_vs_surface | high | obj:bowl_1 | obj:pot | bowl_1 / prop_pot_merged_MAT_atlas_2 | depth 34 mm | 1 | 88 |  |
| rat_sunk | high | rat:blancher | prop:props_glass_merged |  / props_glass_merged | depth 50 mm | 1 | 92 |  |
| rat_sunk | high | rat:peeler_2 | obj:tomato_1 |  / tom_peeling_skin | depth 50 mm | 1 | 184 |  |
| rat_sunk | high | rat:scorer | obj:tomato_3 |  / tom_quartered_2_1 | depth 38 mm | 1 | 312 |  |
| rat_sunk | high | rat:chopper | obj:tomato_2 |  / tom_quartered_2_1 | depth 41 mm | 1 | 336 |  |
| rat_sunk | high | rat:porter_a | obj:bowl_3 |  | depth 36 mm | 1 | 392 |  |
| rat_float | high | rat:porter_b | obj:compost |  / compost_contents | gap 35 mm | 1 | 396 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (thighL) | depth 36 mm | 1 | 440 |  |
| rat_float | high | rat:scallion_wash | kitchen |  / kitchen_cabinets | gap 52 mm | 1 | 600 |  |
| rat_sunk | high | rat:porter_a | kitchen |  / kitchen_counter | depth 35 mm | 1 | 600 |  |
| held_vs_surface | high | obj:bowl_1 | obj:bowl_3 | bowl_1 / bowl_3 | depth 50 mm | 1 | 628 |  |
| poke:rat_float | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | gap 34 mm | 1 | 104.5 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (spine_01) | depth 25 mm | 24 | 47.4-50.5,94.4-97.5,108.4-111.5,116.4-11… |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (hips/tail_01) | depth 31 mm | 6 | 4-12,28,368,676 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (spine_01) | depth 18 mm | 46 | 48-64,72-80,88-104,112,120,128-132,140,1… |  |
| rat_prop | high | obj:bowl_1 | rat:seasoner | bowl_1 / seasoner (spine_01) | depth 33 mm | 1 | 632 |  |
| rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 31 mm | 5 | 120,216,276,364,672 |  |
| held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets / prop_pot_merged_MAT_atlas_2 | depth 31 mm | 3 | 92-100 |  |
| poke:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (toeR) | depth 25 mm | 15 | 103.5-111.5,117-118.5,125,131.4-136.5 |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (finger_4_02R) | depth 19 mm | 32 | 12,28-32,40,48,60-64,80,88,96,108,120,12… |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (tail_03) | depth 29 mm | 2 | 516,680 |  |
| needle:held_vs_surface | high | obj:plating_spider | prop:stand_noodle_cook | dyn_spider_merged_MAT_atlas_2 / stand_noodle_cook_body | depth 24 mm | 15 | 354-410 |  |
| held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 29 mm | 1 | 88 |  |
| rat_prop | high | kitchen | rat:plater | kitchen_cabinets / plater (tail_01) | depth 25 mm | 12 | 28,48,116,228,236,260,500,532,560,572,61… |  |
| obj_float | high | obj:plate_egg |  |  | gap 12 mm | 70 | 440-716 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (forearmR) | depth 27 mm | 7 | 356-360,368,376-380,428-432 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (thighL/hips) | depth 28 mm | 3 | 0-8 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (hips) | depth 22 mm | 16 | 350-410 |  |
| rat_rat | high | rat:seasoner | rat:taster | seasoner / taster (spine_01/upper_armL) | depth 26 mm | 3 | 172,436-440 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (hips) | depth 27 mm | 1 | 388 |  |
| needle:rat_rat | high | rat:chef | rat:taster | chef / taster (finger_4_02L/spine_02) | depth 22 mm | 15 | 350-378,386-410 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (hips/thighL) | depth 26 mm | 2 | 396-400 |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (ear_01R) | depth 10 mm | 53 | 4-8,88,104,124-132,140-156,164-172,180-1… |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeling_skin / peeler_2 (forearmR) | depth 26 mm | 2 | 184,192 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (forearmR) | depth 26 mm | 2 | 428-432 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_quartered_2_1 / chopper (spine_01) | depth 24 mm | 7 | 52,92-96,124,140,164,336 |  |
| rat_float | high | rat:porter_b | kitchen |  / kitchen_cabinets | gap 26 mm | 1 | 376 |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (forearmL) | depth 23 mm | 8 | 352,360-368,424,436,448-452 |  |
| rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (head/hips) | depth 26 mm | 1 | 32 |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 25 mm | 3 | 492,504,516 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 90 | 360-716 |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (ear_01L) | depth 24 mm | 2 | 392-396 |  |
| needle:held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_02) | depth 20 mm | 16 | 350-410 |  |
| obj_float | high | obj:spider |  |  | gap 15 mm | 28 | 0-108 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (toeR) | depth 24 mm | 3 | 508,692,708 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 216 |  |
| needle:rat_prop | high | kitchen | rat:plater | kitchen_cabinets / plater (hips) | depth 19 mm | 16 | 560-620 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 24 mm | 2 | 0-4 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 1 | 8 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 1 | 8 |  |
| poke:rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 24 mm | 2 | 96.5-97.5 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 1 | 196 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (hips/forearmL) | depth 23 mm | 4 | 320,600,612,620 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 8 | 0-4,320-340 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 180 | 0-716 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (spine_01) | depth 24 mm | 2 | 372,436 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (hips) | depth 23 mm | 4 | 360-368,420 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (ear_01R) | depth 24 mm | 1 | 544 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 48 | 140-200,350-410,560-620 |  |
| rat_sunk | high | rat:porter_a | obj:egg_bowl |  / egg_bowl | depth 23 mm | 1 | 380 |  |
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (thighR) | depth 19 mm | 12 | 8,20,32-36,104,140,160,212,260,576,620,7… |  |
| rat_prop | high | obj:tomato_3 | rat:chopper | tom_peeled_flesh / chopper (ear_01R) | depth 22 mm | 3 | 300-304,336 |  |
| held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_whole_skin / scorer (ear_01R) | depth 23 mm | 2 | 16-20 |  |
| held_vs_surface | high | kitchen | obj:bowl_1 | kitchen_counter / bowl_1 | depth 23 mm | 1 | 600 |  |
| poke:held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 22 mm | 5 | 116.4-117,135-137.5 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (thighR) | depth 19 mm | 12 | 344-348,388-392,400-424,432 |  |
| rat_prop | high | obj:towel | rat:cracker_1 | towel / cracker_1 (forearmL) | depth 17 mm | 19 | 0-20,28-40,172,252,260,320,328,676,684,6… |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (ear_01R) | depth 23 mm | 1 | 280 |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 90 | 360-716 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (thighR) | depth 22 mm | 2 | 592,616 |  |
| needle:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_03) | depth 18 mm | 16 | 140-200 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 22 mm | 2 | 236-240 |  |
| held_vs_surface | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 22 mm | 1 | 300 |  |
| needle:rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (tail_05) | depth 22 mm | 1 | 350 |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_cabinets | depth 22 mm | 1 | 12 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 21 mm | 4 | 0-12 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_01) | depth 22 mm | 2 | 352-356 |  |
| rat_rat | high | rat:porter_a | rat:seasoner | porter_a / seasoner (thighR/spine_01) | depth 21 mm | 3 | 296,304-308 |  |
| rat_rat | high | rat:noodle_cook | rat:plater | noodle_cook / plater (ear_01R/spine_02) | depth 21 mm | 2 | 0,612 |  |
| poke:held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 5 | 101.4-103.5,116.4-117 |  |
| needle:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_10) | depth 20 mm | 7 | 140,156,164-172,188-192 |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (head) | depth 20 mm | 7 | 49.5-50.5,104.5,119.5,132.4-135 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (hips) | depth 21 mm | 2 | 94.4-95 |  |
| poke:rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (thighR/hips) | depth 22 mm | 1 | 95 |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 92 | 0-64,420-716 |  |
| poke:held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 4 | 47.4-50.5 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (hips) | depth 17 mm | 15 | 96,248,272,460-464,476,488-492,504,524,5… |  |
| held_vs_surface | high | obj:plating_spider | obj:spider | dyn_spider_merged_MAT_atlas_2 / spider_basket | depth 21 mm | 1 | 148 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 21 mm | 2 | 132,140 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (thighL) | depth 21 mm | 1 | 68 |  |
| held_vs_holder | high | obj:colander | rat:plater | prop_colander_merged_MAT_atlas_2 / plater (spine_02) | depth 20 mm | 3 | 436,480-484 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (tail_13) | depth 11 mm | 30 | 112-124,132,140,156-176,184,192,200-212,… |  |
| needle:rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 21 mm | 1 | 140 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 2 | 128,144 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (spine_01) | depth 20 mm | 2 | 16-20 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_14) | depth 18 mm | 10 | 4-40 |  |
| rat_prop | high | obj:egg_2 | rat:porter_b | egg_whole / porter_b (spine_01) | depth 21 mm | 1 | 28 |  |
| held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 1 | 76 |  |
| poke:held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 1 | 127.5 |  |
| needle:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (forearmL) | depth 11 mm | 30 | 144-148,156-160,172-176,188-192,354-358,… |  |
| poke:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 12 mm | 27 | 48-50.5,94.4-97.5,102-111.5,116.4-119.5,… |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 1 | 48 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_a_merged_MAT_atlas_2 / porter_b (ear_01L) | depth 20 mm | 3 | 40,64,552 |  |
| poke:rat_prop | high | obj:spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (neck) | depth 16 mm | 12 | 47.4-50.5,95-110.5 |  |
| poke:obj_float | high | obj:spider |  |  | gap 15 mm | 15 | 47.4-50.5,94.4-110.5 |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 19 mm | 4 | 28-32,40-44 |  |
| rat_prop | high | obj:salt | rat:seasoner | prop_salt_merged_FOOD_atlas_6 / seasoner (spine_02) | depth 19 mm | 1 | 176 |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (toeR) | depth 12 mm | 22 | 128,144,152,180,336,348,356,448,456,464,… |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (upper_armR) | depth 18 mm | 4 | 24,32-40 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (shinR/hips) | depth 19 mm | 1 | 40 |  |
| rat_sunk | high | rat:blancher | prop:stand_reader |  / stand_reader_merged_MAT_atlas_2 | depth 19 mm | 1 | 684 |  |
| poke:rat_sunk | high | rat:scallion_cut | obj:dish_whites |  / fill | depth 19 mm | 1 | 94.4 |  |
| rat_float | high | rat:porter_a | kitchen |  / kitchen_counter | gap 18 mm | 3 | 296,388,408 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 47.4-50.5,94.4-111.5,116.4-119.5,124.4-1… |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 4 | 24,32-40 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 2 | 0-4 |  |
| prop_prop | high | kitchen | obj:noodle_clump_3 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 18 mm | 1 | 464 |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (toeR) | depth 15 mm | 10 | 12,68,112,208,316,492,552,560,636,704 |  |
| needle:rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (upper_armL) | depth 18 mm | 1 | 350 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (ear_01L) | depth 17 mm | 4 | 24,32-40 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (upper_armR/hips) | depth 17 mm | 2 | 428-432 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (thighR) | depth 18 mm | 1 | 96 |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (ear_01R) | depth 18 mm | 1 | 608 |  |
| held_vs_holder | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01L) | depth 18 mm | 1 | 156 |  |
| rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (spine_01) | depth 18 mm | 1 | 400 |  |
| needle:obj_float | high | obj:plate_egg |  |  | gap 12 mm | 16 | 560-620 |  |
| rat_rat | high | rat:blancher | rat:cracker_1 | blancher / cracker_1 (ear_01L/spine_02) | depth 17 mm | 1 | 16 |  |
| rat_sunk | high | rat:porter_b | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 17 mm | 1 | 64 |  |
| rat_prop | high | obj:salt | rat:taster | prop_salt_merged_FOOD_atlas_6 / taster (spine_01) | depth 17 mm | 1 | 172 |  |
| poke:rat_sunk | high | rat:noodle_cook | obj:long_chopsticks |  / dyn_chopsticks_b | depth 17 mm | 1 | 108.4 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (ear_01R/thighL) | depth 17 mm | 2 | 118.5-119.5 |  |
| poke:held_vs_surface | high | obj:carton | obj:egg_4 | carton / egg_whole | depth 17 mm | 2 | 126.5-127.5 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (footR) | depth 16 mm | 4 | 48,96,572-576 |  |
| rat_prop | high | obj:ice_bath | rat:blancher | prop_ice_bath_merged_MAT_atlas_2 / blancher (thighR) | depth 17 mm | 1 | 92 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (forearmL) | depth 17 mm | 1 | 256 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (footL) | depth 17 mm | 1 | 372 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 33 | 112-144,152-164,172-188,196-208,216-228,… |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (ear_01R) | depth 17 mm | 1 | 612 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_FOOD_atlas_6 / seasoner (head) | depth 16 mm | 2 | 172,184 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 12 mm | 16 | 140-200 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (spine_01/head) | depth 16 mm | 3 | 36,292,332 |  |
| needle:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 32 | 350-410,560-620 |  |
| rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (ear_01R/thighL) | depth 16 mm | 1 | 108 |  |
| rat_prop | high | obj:carton | rat:chopper | carton / chopper (forearmL) | depth 16 mm | 1 | 324 |  |
| rat_rat | high | rat:blancher | rat:plater | blancher / plater (ear_01R/shoulderL) | depth 16 mm | 3 | 0,260-264 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (handL/head) | depth 16 mm | 3 | 8,332,372 |  |
| rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (spine_01) | depth 16 mm | 1 | 28 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (spine_01) | depth 15 mm | 4 | 296,308,612,620 |  |
| held_vs_holder | high | obj:scallions | rat:scallion_wash | scal_whole_leaves / scallion_wash (head) | depth 16 mm | 1 | 44 |  |
| rat_prop | high | obj:oil_dish | rat:seasoner | oil_dish / seasoner (shinL) | depth 16 mm | 1 | 440 |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (thighL) | depth 15 mm | 4 | 44-48,92,372 |  |
| rat_prop | high | obj:wok_eggs | rat:taster | scrambled_egg / taster (thighL) | depth 15 mm | 3 | 380-384,428 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (forearmR) | depth 15 mm | 2 | 604,620 |  |
| held_vs_surface | high | obj:bowl_3 | obj:colander | bowl_3 / prop_colander_merged_MAT_atlas_2 | depth 16 mm | 1 | 480 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (spine_02) | depth 15 mm | 2 | 100-104 |  |
| poke:rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (tail_14) | depth 11 mm | 15 | 109-111.5,116.4-119.5,124.4-133,137.5 |  |
| needle:held_vs_surface | high | kitchen | obj:plating_spider | kitchen_cabinets / spider_basket | depth 11 mm | 15 | 354-410 |  |
| rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (upper_armL/thighR) | depth 15 mm | 2 | 96,328 |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (shinR/ear_01R) | depth 15 mm | 1 | 440 |  |
| rat_sunk | high | rat:taster | obj:oil_dish |  | depth 15 mm | 1 | 436 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_scored_skin / chopper (forearmR) | depth 15 mm | 2 | 40,336 |  |
| poke:rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (thighL) | depth 15 mm | 2 | 47.4-48 |  |
| rat_prop | high | prop:prop_crock | rat:scorer | prop_crock_merged_MAT_atlas_2 / scorer (thighL) | depth 15 mm | 1 | 316 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (forearmL) | depth 15 mm | 1 | 80 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (spine_02) | depth 15 mm | 1 | 340 |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (tail_06) | depth 13 mm | 6 | 36-40,100,308,316,324 |  |
| held_vs_surface | high | obj:bowl_3 | obj:recipe_card | bowl_3 / recipe_card | depth 15 mm | 1 | 296 |  |
| rat_rat | high | rat:porter_b | rat:seasoner | porter_b / seasoner (spine_01/ear_01L) | depth 15 mm | 1 | 660 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (thighL/ear_01L) | depth 14 mm | 3 | 352,360,368 |  |
| needle:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (tail_03) | depth 11 mm | 10 | 140,152-160,176-196 |  |
| rat_rat | high | rat:blancher | rat:seasoner | blancher / seasoner (thighR/head) | depth 14 mm | 2 | 208,636 |  |
| rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (upper_armL/spine_02) | depth 14 mm | 1 | 620 |  |
| needle:rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (tail_14) | depth 11 mm | 10 | 140,156-164,172-176,184-196 |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (toeR) | depth 12 mm | 7 | 50.5,95-97.5,110.5-111.5,125-126.5 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01R) | depth 14 mm | 3 | 128-132,160 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 13 mm | 2 | 184-188 |  |
| needle:prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 16 | 560-620 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_2 | cracker_1 / peeler_2 (spine_01/spine_02) | depth 14 mm | 1 | 336 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_quartered_1_2 / tom_quartered_0_1 | depth 13 mm | 3 | 328-336 |  |
| held_vs_surface | high | obj:carton | obj:scallions | carton / scal_whole_leaves | depth 13 mm | 1 | 28 |  |
| rat_float | high | rat:taster | kitchen |  / kitchen_counter | gap 13 mm | 1 | 352 |  |
| rat_float | high | rat:cracker_1 | kitchen |  / kitchen_counter | gap 13 mm | 1 | 388 |  |
| rat_float | high | rat:plater | kitchen |  / kitchen_counter | gap 13 mm | 1 | 536 |  |
| poke:rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_cracked / cracker_1 (forearmR) | depth 13 mm | 1 | 118.5 |  |
| needle:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (shinL) | depth 9 mm | 15 | 144-200 |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_counter | gap 13 mm | 1 | 64 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (hips) | depth 12 mm | 4 | 108,196,224,236 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (shinR) | depth 10 mm | 10 | 136,144,172,188,208,248,256-260,268,284 |  |
| rat_sunk | high | rat:seasoner | obj:salt |  / prop_salt_merged_MAT_atlas_2 | depth 13 mm | 1 | 176 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 3 | 608-616 |  |
| poke:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (shinL) | depth 10 mm | 9 | 108.4,117-119.5,124.4-125,131.4,136.5-13… |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (chest) | depth 13 mm | 1 | 436 |  |
| rat_prop | high | obj:tomato_3 | rat:scorer | tom_quartered_2_1 / scorer (hips) | depth 13 mm | 1 | 312 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 11 mm | 6 | 384,404,424-432,452 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (ear_01R/hips) | depth 13 mm | 1 | 92 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_counter / spider_basket | depth 11 mm | 7 | 116,136,156,180,220,240,256 |  |
| needle:rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (footR) | depth 8 mm | 16 | 350-410 |  |
| rat_float | high | rat:scallion_cut | kitchen |  / kitchen_counter | gap 12 mm | 2 | 336,492 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_quartered_2_1 / chopper (head) | depth 12 mm | 1 | 340 |  |
| rat_prop | high | obj:egg_4 | rat:porter_b | egg_whole / porter_b (tail_13) | depth 12 mm | 1 | 396 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 8 | 36-40,68-72,112,144,156,208 |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter / peeler_1 (upper_armR) | depth 12 mm | 2 | 236,616 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 11 mm | 5 | 368,468,520,528,536 |  |
| rat_sunk | high | rat:porter_a | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 1 | 412 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (shinL/hips) | depth 12 mm | 1 | 44 |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (toeR) | depth 10 mm | 6 | 224-228,272,432,604,640 |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (shinR) | depth 11 mm | 4 | 372,408-412,420 |  |
| needle:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (spine_02) | depth 8 mm | 13 | 152-200 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (finger_1_02L) | depth 11 mm | 4 | 296-300,308-312 |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (hips) | depth 12 mm | 1 | 432 |  |
| held_vs_holder | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (shinL) | depth 11 mm | 3 | 600-604,624 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (head) | depth 12 mm | 1 | 308 |  |
| poke:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 17 | 116.4-119.5,124.4-137.5 |  |
| held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 11 mm | 1 | 88 |  |
| rat_prop | high | obj:colander | rat:cracker_1 | colander_body / cracker_1 (spine_02) | depth 11 mm | 1 | 480 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (thighR) | depth 10 mm | 6 | 104,448,468,492,520,544 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (thighR) | depth 11 mm | 3 | 464,480,556 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 5 | 104.5,117-118.5,136.5-137.5 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_b | noodle_cook / porter_b (tail_01/tail_11) | depth 11 mm | 1 | 8 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 1 | 304 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_b | egg_bowl / porter_b (head) | depth 11 mm | 1 | 320 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (shinL) | depth 11 mm | 3 | 192,268,276 |  |
| rat_prop | high | obj:compost | rat:blancher | compost_bowl / blancher (shoulderL) | depth 11 mm | 2 | 128,168 |  |
| needle:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (tail_02) | depth 6 mm | 16 | 140-200 |  |
| needle:rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (spine_02) | depth 11 mm | 1 | 350 |  |
| poke:rat_prop | high | obj:compost | rat:blancher | compost_bowl / blancher (chest) | depth 11 mm | 2 | 126.5-127.5 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:chopper | prop_fruit_bowl_merged_MAT_atlas_2 / chopper (spine_02) | depth 11 mm | 1 | 324 |  |
| rat_prop | high | obj:recipe_card | rat:peeler_1 | recipe_card / peeler_1 (spine_01) | depth 11 mm | 1 | 632 |  |
| poke:held_vs_holder | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (head) | depth 11 mm | 1 | 103.5 |  |
| rat_sunk | high | rat:blancher | obj:knife |  / dyn_knife_merged_MAT_atlas_2 | depth 11 mm | 1 | 60 |  |
| prop_prop | high | kitchen | obj:egg_4 | kitchen_cabinets / egg_whole | depth 11 mm | 1 | 28 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 11 mm | 1 | 268 |  |
| held_vs_surface | high | obj:carton | obj:knife | carton / dyn_knife_merged_MAT_atlas_2 | depth 11 mm | 1 | 316 |  |
| rat_prop | high | prop:stand_chef | rat:noodle_cook | stand_chef_merged_MAT_atlas_2 / noodle_cook (head) | depth 11 mm | 1 | 612 |  |
| held_vs_holder | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (head) | depth 10 mm | 2 | 76,104 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (spine_02) | depth 11 mm | 1 | 176 |  |
| rat_prop | high | prop:stand_porters_group | rat:peeler_1 | stand_porter_a_merged_MAT_atlas_2 / peeler_1 (head) | depth 11 mm | 1 | 608 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged_MAT_atlas_2 / porter_a (spine_02) | depth 11 mm | 1 | 380 |  |
| prop_prop | high | obj:noodles | prop:prop_dish_rack | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_dish_rack_merged_MAT_atlas_2 | depth 10 mm | 1 | 408 |  |
| rat_float | high | rat:taster | prop:stand_chef |  / stand_chef_merged_MAT_atlas_2 | gap 10 mm | 1 | 428 |  |
| rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (upper_armL/hips) | depth 10 mm | 1 | 520 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (finger_1_02L) | depth 10 mm | 3 | 16,300,336 |  |
| prop_prop | high | kitchen | obj:egg_3 | kitchen_cabinets / egg_whole | depth 10 mm | 1 | 28 |  |
| rat_prop | high | obj:scallions | rat:scallion_cut | scal_whole_band / scallion_cut (spine_02) | depth 10 mm | 1 | 64 |  |
| needle:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 16 | 560-620 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (thighL) | depth 10 mm | 1 | 312 |  |
| rat_prop | high | misc:letterboard | rat:peeler_2 | ? / peeler_2 (tail_14) | depth 9 mm | 4 | 584-596 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (upper_armR/thighL) | depth 10 mm | 1 | 676 |  |
| rat_prop | high | prop:stand_reader | rat:blancher | stand_reader_merged_MAT_atlas_2 / blancher (shinR) | depth 10 mm | 1 | 684 |  |
| needle:held_vs_surface | high | obj:spider | prop:prop_pepper | dyn_spider_merged_MAT_atlas_2 / prop_pepper_merged_MAT_atlas_2 | depth 5 mm | 15 | 144-200 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (upper_armR) | depth 10 mm | 2 | 324-328 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (head) | depth 10 mm | 1 | 380 |  |
| held_vs_surface | high | obj:egg_3 | obj:scallions | egg_whole / scal_whole_leaves | depth 10 mm | 1 | 28 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 10 mm | 1 | 268 |  |
| held_vs_holder | high | obj:plate_egg | rat:taster | plate_egg / taster (shoulderL) | depth 10 mm | 1 | 432 |  |
| rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (ear_01L) | depth 9 mm | 3 | 28,40-44 |  |
| held_vs_surface | high | obj:scallions | prop:stand_porters_group | scal_whole_leaves / stand_porter_a_merged_MAT_atlas_2 | depth 9 mm | 2 | 40-44 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_03) | depth 10 mm | 1 | 36 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (thighR) | depth 9 mm | 4 | 340,356,364,396 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / spider_basket | depth 9 mm | 4 | 340,348-352,360 |  |
| rat_prop | high | prop:prop_serving_plate | rat:porter_a | prop_serving_plate_merged_MAT_atlas_2 / porter_a (footL) | depth 9 mm | 2 | 584,596 |  |
| rat_prop | high | prop:prop_wine | rat:chopper | prop_wine_merged_MAT_atlas_2 / chopper (spine_02) | depth 10 mm | 1 | 316 |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (head/head) | depth 10 mm | 1 | 620 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (thighR) | depth 9 mm | 2 | 376-380 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_a | stand_porter_a_merged_MAT_atlas_2 / porter_a (head) | depth 9 mm | 1 | 408 |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (toeR) | depth 8 mm | 4 | 24,36,196,316 |  |
| prop_prop | high | kitchen | obj:egg_1 | kitchen_cabinets / egg_whole | depth 9 mm | 1 | 28 |  |
| rat_prop | high | prop:prop_mug | rat:scallion_wash | prop_mug_merged_MAT_atlas_2 / scallion_wash (chest) | depth 9 mm | 1 | 628 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 8 mm | 6 | 0-20 |  |
| poke:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (footL) | depth 8 mm | 6 | 47.4-49.5,110.5,116.4-117 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 9 mm | 1 | 28 |  |
| needle:rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (thighR/ear_01L) | depth 9 mm | 1 | 350 |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (head) | depth 8 mm | 4 | 232,248,260,660 |  |
| poke:rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (tail_05) | depth 9 mm | 1 | 108.4 |  |
| rat_prop | high | obj:sponge | rat:plater | dyn_sponge_merged_MAT_atlas_2 / plater (thighR) | depth 9 mm | 2 | 432,472 |  |
| held_vs_surface | high | kitchen | obj:carton | kitchen_cabinets / carton | depth 9 mm | 1 | 28 |  |
| held_vs_holder | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (forearmR) | depth 9 mm | 1 | 336 |  |
| poke:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (footL) | depth 9 mm | 2 | 47.4-50.5 |  |
| rat_rat | high | rat:blancher | rat:scorer | blancher / scorer (head/tail_01) | depth 9 mm | 1 | 60 |  |
| rat_prop | high | obj:pot | rat:peeler_1 | prop_pot_merged_MAT_atlas_2 / peeler_1 (neck) | depth 9 mm | 1 | 76 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 6 | 0-20 |  |
| poke:rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (tail_14) | depth 5 mm | 12 | 47.4-50.5,95-96.5,101.4-104.5,117,127.5,… |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 9 mm | 2 | 296-300 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01R) | depth 9 mm | 1 | 88 |  |
| rat_prop | high | obj:oil_dish | rat:scallion_cut | oil_dish / scallion_cut (shinR) | depth 9 mm | 1 | 404 |  |
| rat_prop | high | prop:prop_pepper | rat:plater | prop_pepper_merged_MAT_atlas_2 / plater (thighL) | depth 9 mm | 1 | 500 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_05) | depth 7 mm | 5 | 96.5-97.5,108.4,124.4,134 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (tail_04/footR) | depth 9 mm | 1 | 28 |  |
| rat_rat | high | rat:blancher | rat:taster | blancher / taster (thighR/tail_03) | depth 9 mm | 1 | 164 |  |
| rat_prop | high | obj:compost | rat:cracker_1 | compost_bowl / cracker_1 (head) | depth 9 mm | 1 | 124 |  |
| held_vs_surface | high | obj:spider | obj:tomato_2 | spider_basket / tom_scored_skin | depth 9 mm | 1 | 168 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (thighR) | depth 9 mm | 1 | 276 |  |
| poke:rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 9 mm | 1 | 116.4 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 6 | 0-20 |  |
| rat_prop | high | obj:egg_3 | rat:porter_b | egg_whole / porter_b (tail_11) | depth 8 mm | 1 | 396 |  |
| rat_prop | high | misc:letterboard | rat:porter_a | ? / porter_a (tail_11) | depth 8 mm | 1 | 600 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 7 mm | 5 | 312,328-340 |  |
| held_vs_surface | high | obj:carton | obj:pot | carton / prop_pot_merged_MAT_atlas_2 | depth 8 mm | 1 | 400 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (thighR) | depth 8 mm | 1 | 448 |  |
| poke:rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (head/thighL) | depth 8 mm | 1 | 108.4 |  |
| poke:rat_rat | high | rat:chopper | rat:cracker_1 | chopper / cracker_1 (shinL/shinR) | depth 8 mm | 1 | 125 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (toeL) | depth 8 mm | 2 | 396,464 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (shoulderL) | depth 8 mm | 1 | 111.5 |  |
| poke:held_vs_surface | high | obj:spider | obj:tomato_1 | spider_basket / tom_scored_calyx | depth 8 mm | 1 | 126.5 |  |
| held_vs_surface | high | obj:carton | obj:egg_1 | carton / egg_whole | depth 8 mm | 1 | 48 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_25 / peeler_1 (head) | depth 8 mm | 1 | 268 |  |
| rat_prop | high | prop:prop_mug | rat:scallion_cut | prop_mug_merged_MAT_atlas_2 / scallion_cut (shinL) | depth 8 mm | 1 | 680 |  |
| needle:rat_prop | high | obj:spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (ear_01L) | depth 6 mm | 7 | 560-564,588-592,600,612-616 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 1 | 24 |  |
| rat_rat | high | rat:blancher | rat:peeler_1 | blancher / peeler_1 (thighR/tail_03) | depth 8 mm | 1 | 632 |  |
| rat_prop | high | prop:stand_blancher | rat:plater | stand_blancher_body / plater (footR) | depth 7 mm | 1 | 564 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (toeR) | depth 7 mm | 2 | 128,212 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (toeR) | depth 6 mm | 4 | 48,108.4-109,135 |  |
| poke:rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (toeR) | depth 7 mm | 1 | 127.5 |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (head) | depth 7 mm | 2 | 432,456 |  |
| poke:rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (footL) | depth 7 mm | 2 | 47.4-50.5 |  |
| poke:held_vs_surface | high | obj:carton | obj:egg_1 | carton / egg_whole | depth 7 mm | 1 | 48 |  |
| poke:prop_prop | high | kitchen | obj:tomato_1 | kitchen_counter / tom_scored_skin | depth 7 mm | 1 | 135 |  |
| poke:rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 7 mm | 1 | 132 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_25 / peeler_2 (head) | depth 7 mm | 1 | 232 |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (forearmL) | depth 7 mm | 1 | 348 |  |
| rat_prop | high | prop:prop_wine | rat:porter_b | prop_wine_merged_MAT_atlas_2 / porter_b (spine_01) | depth 7 mm | 1 | 400 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_FOOD_atlas_16 / porter_b (tail_14) | depth 7 mm | 1 | 404 |  |
| needle:rat_rat | high | rat:blancher | rat:plater | blancher / plater (shinR/tail_13) | depth 7 mm | 1 | 152 |  |
| rat_prop | high | obj:wok_eggs | rat:chef | scrambled_egg / chef (spine_01) | depth 7 mm | 1 | 428 |  |
| rat_rat | high | rat:chopper | rat:cracker_1 | chopper / cracker_1 (thighR/tail_03) | depth 7 mm | 1 | 72 |  |
| rat_prop | high | obj:plate_egg | rat:porter_a | plate_egg / porter_a (tail_01) | depth 7 mm | 1 | 596 |  |
| held_vs_holder | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (upper_armR) | depth 6 mm | 2 | 84-88 |  |
| needle:rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (tail_08) | depth 6 mm | 2 | 608-612 |  |
| rat_prop | high | obj:plate_egg | rat:chef | plate_egg / chef (spine_01) | depth 6 mm | 1 | 428 |  |
| rat_rat | high | rat:cracker_1 | rat:scorer | cracker_1 / scorer (tail_08/thighR) | depth 6 mm | 1 | 48 |  |
| rat_prop | high | obj:sponge | rat:blancher | dyn_sponge_merged_MAT_atlas_2 / blancher (thighL) | depth 6 mm | 1 | 64 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:scorer | cracker_1 / scorer (tail_08/thighR) | depth 6 mm | 1 | 48 |  |
| needle:rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (tail_10) | depth 5 mm | 4 | 580,588,600-604 |  |
| rat_prop | high | obj:pot | rat:scallion_cut | prop_pot_merged_MAT_atlas_2 / scallion_cut (head) | depth 6 mm | 1 | 380 |  |
| rat_prop | high | misc:posters | rat:porter_a | ? / porter_a (spine_01) | depth 6 mm | 1 | 292 |  |
| rat_prop | high | prop:prop_serving_plate | rat:seasoner | prop_serving_plate_merged_MAT_atlas_2 / seasoner (tail_14) | depth 6 mm | 1 | 436 |  |
| held_vs_holder | high | obj:ladle | rat:plater | dyn_ladle_merged_MAT_atlas_2 / plater (head) | depth 6 mm | 1 | 560 |  |
| needle:held_vs_holder | high | obj:ladle | rat:plater | dyn_ladle_merged_MAT_atlas_2 / plater (head) | depth 6 mm | 1 | 560 |  |
| poke:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 4 | 47.4-50.5 |  |
| rat_prop | high | prop:prop_serving_plate | rat:scallion_cut | prop_serving_plate_merged_MAT_atlas_2 / scallion_cut (tail_10) | depth 6 mm | 1 | 400 |  |
| poke:rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (footL) | depth 6 mm | 1 | 47.4 |  |
| poke:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 5 mm | 3 | 103.5,116.4,126.5 |  |
| held_vs_surface | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 6 mm | 2 | 68,416 |  |
| rat_prop | high | obj:tasting_spoon | rat:porter_a | tasting_spoon / porter_a (tail_08) | depth 6 mm | 1 | 4 |  |
| rat_prop | high | prop:prop_bowls | rat:plater | prop_bowls_merged_MAT_atlas_2 / plater (finger_4_02R) | depth 6 mm | 1 | 564 |  |
| poke:rat_prop | high | prop:prop_bowls | rat:blancher | prop_bowls_merged_MAT_atlas_2 / blancher (tail_14) | depth 6 mm | 1 | 110.5 |  |
| poke:rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (forearmL) | depth 5 mm | 3 | 127.5-132 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 5 | 320-336 |  |
| held_vs_holder | high | obj:plating_spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 5 mm | 2 | 468-472 |  |
| needle:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 1 | 140 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 2 | 264-268 |  |
| rat_prop | high | obj:tomato_3 | rat:noodle_cook | tom_scored_skin / noodle_cook (tail_14) | depth 6 mm | 1 | 84 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (forearmR/forearmR) | depth 6 mm | 1 | 368 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:porter_b | prop_scallion_dishes_merged_MAT_atlas_2 / porter_b (forearmR) | depth 6 mm | 1 | 692 |  |
| poke:rat_rat | high | rat:blancher | rat:taster | blancher / taster (thighR/spine_02) | depth 6 mm | 1 | 131.4 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 4 mm | 5 | 84,232,280,288,312 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (tail_08) | depth 5 mm | 1 | 0 |  |
| held_vs_surface | high | obj:scallions | prop:prop_dish_rack | scal_whole_leaves / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 1 | 40 |  |
| held_vs_holder | high | obj:compost | rat:peeler_2 | compost_bowl / peeler_2 (ear_01R) | depth 5 mm | 1 | 620 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_MAT_atlas_2 / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 2 | 92,384 |  |
| rat_prop | high | obj:towel | rat:blancher | towel / blancher (hips) | depth 5 mm | 1 | 16 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (ear_01R) | depth 5 mm | 2 | 352,428 |  |
| rat_prop | high | obj:spider | rat:porter_b | dyn_spider_merged_MAT_atlas_2 / porter_b (shoulderR) | depth 5 mm | 1 | 12 |  |
| held_vs_holder | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 5 mm | 2 | 456-460 |  |
| rat_rat | high | rat:cracker_1 | rat:noodle_cook | cracker_1 / noodle_cook (footL/tail_05) | depth 5 mm | 1 | 16 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (forearmL) | depth 5 mm | 1 | 24 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (toeR) | depth 5 mm | 1 | 48 |  |
| rat_rat | high | rat:plater | rat:scallion_cut | plater / scallion_cut (tail_07/footL) | depth 5 mm | 1 | 436 |  |
| rat_prop | high | obj:ice_bath | rat:plater | prop_ice_bath_merged_MAT_atlas_2 / plater (spine_01) | depth 5 mm | 1 | 516 |  |
| rat_prop | high | prop:prop_mug | rat:peeler_1 | prop_mug_merged_MAT_atlas_2 / peeler_1 (shinR) | depth 5 mm | 1 | 596 |  |
| poke:rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (forearmL) | depth 5 mm | 1 | 136.5 |  |
| poke:rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (tail_07) | depth 5 mm | 1 | 47.4 |  |
| poke:held_vs_surface | high | obj:pot | obj:salt | prop_pot_merged_MAT_atlas_2 / prop_salt_merged_FOOD_atlas_6 | depth 5 mm | 1 | 94.4 |  |
| needle:held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / spider_basket | depth 5 mm | 1 | 350 |  |
| rat_prop | high | obj:spider | rat:porter_a | dyn_spider_merged_MAT_atlas_2 / porter_a (hips) | depth 5 mm | 1 | 28 |  |
| rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (forearmL) | depth 5 mm | 1 | 88 |  |
| rat_rat | high | rat:peeler_2 | rat:scallion_cut | peeler_2 / scallion_cut (thighL/finger_4_02R) | depth 5 mm | 1 | 388 |  |
| rat_prop | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (head) | depth 5 mm | 1 | 420 |  |
| rat_prop | high | prop:stand_chef | rat:chef | stand_chef_merged_MAT_atlas_2 / chef (tail_05) | depth 5 mm | 1 | 428 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_2 | spoon / cracker_2 (head) | depth 5 mm | 1 | 572 |  |
| held_vs_surface | high | obj:compost | prop:prop_garlic | compost_bowl / prop_garlic_merged_FOOD_atlas_6 | depth 5 mm | 1 | 608 |  |
| rat_prop | high | prop:prop_board | rat:peeler_1 | prop_board_merged_MAT_atlas_2 / peeler_1 (head) | depth 5 mm | 1 | 636 |  |
| poke:rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (tail_03/thighL) | depth 5 mm | 1 | 125 |  |
| needle:rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (footL) | depth 5 mm | 1 | 350 |  |
| rat_rat | high | rat:plater | rat:taster | plater / taster (head/thighR) | depth 5 mm | 1 | 528 |  |
| rat_prop | high | obj:recipe_card | rat:chopper | recipe_card / chopper (shinR) | depth 5 mm | 1 | 660 |  |
| poke:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (upper_armR) | depth 5 mm | 1 | 133 |  |
| rat_prop | high | obj:egg_1 | rat:blancher | egg_cracked / blancher (tail_14) | depth 4 mm | 1 | 168 |  |
| rat_prop | high | obj:compost | rat:porter_b | compost_bowl / porter_b (tail_14) | depth 4 mm | 1 | 396 |  |
| rat_rat | high | rat:blancher | rat:peeler_2 | blancher / peeler_2 (head/shinL) | depth 4 mm | 1 | 60 |  |
| held_vs_holder | high | obj:plating_spider | rat:noodle_cook | dyn_spider_merged_MAT_atlas_2 / noodle_cook (head) | depth 4 mm | 1 | 356 |  |
| poke:held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 4 mm | 1 | 49.5 |  |
| needle:rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (tail_14) | depth 4 mm | 1 | 564 |  |
| rat_prop | high | prop:prop_oil | rat:blancher | prop_oil_merged_MAT_atlas_2 / blancher (thighR) | depth 4 mm | 1 | 160 |  |
| held_vs_surface | high | obj:knife | prop:prop_fruit_bowl | dyn_knife_merged_MAT_atlas_2 / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 4 mm | 1 | 324 |  |
| rat_prop | high | obj:tasting_spoon | rat:plater | tasting_spoon / plater (shinL) | depth 4 mm | 1 | 520 |  |
| poke:rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (tail_03) | depth 4 mm | 1 | 47.4 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (forearmL) | depth 4 mm | 1 | 316 |  |
| held_vs_surface | high | obj:pot | prop:prop_fruit_bowl | prop_pot_merged_MAT_atlas_2 / prop_fruit_bowl_merged_MAT_atlas_2 | depth 4 mm | 1 | 400 |  |
| rat_prop | high | obj:dish_whites | rat:taster | dish_whites / taster (tail_14) | depth 4 mm | 1 | 424 |  |
| rat_prop | high | kitchen | rat:chef | kitchen_cabinets / chef (toeL) | depth 4 mm | 1 | 456 |  |
| rat_prop | high | obj:carton | rat:cracker_1 | carton / cracker_1 (head) | depth 4 mm | 1 | 48 |  |
| rat_prop | high | obj:recipe_card | rat:porter_b | recipe_card / porter_b (hips) | depth 4 mm | 1 | 296 |  |
| poke:no_support | high | rat:noodle_cook |  |  |  | 6 | 94.4-102 |  |
| no_support | high | rat:noodle_cook |  |  |  | 3 | 92-100 |  |
| no_support | high | rat:blancher |  |  |  | 1 | 72 |  |
| rat_overlap | high | rat:porter_a | rat:porter_b |  | dist 0.0341 m | 2 | 12,368 |  |
| rat_overlap | high | rat:seasoner | rat:porter_a |  | dist 0.0201 m | 1 | 296 |  |
| rat_overlap | high | rat:cracker_1 | rat:peeler_2 |  | dist 0.0091 m | 1 | 336 |  |
| rat_overlap | high | rat:cracker_1 | rat:scallion_cut |  | dist 0.0335 m | 1 | 396 |  |
| rat_overlap | high | rat:chef | rat:cracker_1 |  | dist 0.0364 m | 1 | 428 |  |
| prop_prop | verify | kitchen | obj:plating_spider | kitchen_wall / spider_basket | depth 16 mm | 3 | 92-100 |  |
| poke:prop_prop | verify | kitchen | obj:plating_spider | kitchen_wall / spider_basket | depth 14 mm | 5 | 94.4-101.4 |  |
| poke:audit_stale_skin | high | rat:noodle_cook |  |  | dist 0.0282 m | 6 | 94.4-102 |  |
| audit_stale_skin | high | rat:noodle_cook |  |  | dist 0.0299 m | 3 | 92-100 |  |
| audit_stale_skin | high | rat:blancher |  |  | dist 0.0229 m | 1 | 72 |  |

## Allowlisted
- prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (94)
- prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (115)
- prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (122)
- prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (48)
- prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (94)
- prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (94)
- prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (32)
- prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (32)
- needle:prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (32)
- needle:prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (128)
- prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (122)
- prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (115)
- needle:prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (48)
- needle:prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (48)
- held_vs_holder obj:bowl_1 / rat:scallion_wash: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:held_vs_surface obj:plating_spider / obj:pot: §gate (b): authored hand/tool contact only: tool tip in its vessel (15)
- needle:prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- rat_prop obj:dish_whites / rat:chef: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (115)
- poke:prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (14)
- needle:prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (112)
- prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (27)
- held_vs_holder obj:dish_greens / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- needle:prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- held_vs_holder obj:oil_dish / rat:chef: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:rat_prop obj:tomato_1 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:bowl_1 / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
- needle:prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (14)
- held_vs_surface obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- poke:held_vs_surface obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- rat_prop obj:egg_1 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (17)
- rat_prop obj:egg_4 / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:egg_3 / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- rat_prop obj:bowl_3 / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:rat_rat rat:chef / rat:taster: paw-to-paw contact (hand-up / crew grip) (1)
- needle:prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (16)
- rat_prop obj:carton / rat:chopper: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (4)
- held_vs_surface obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (2)
- rat_prop obj:egg_4 / rat:porter_b: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:ladle / rat:plater: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:egg_1 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (3)
- poke:prop_prop obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (3)
- prop_prop obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- poke:prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- prop_prop obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- rat_prop obj:skins_3 / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:rat_prop obj:spider / rat:plater: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:oil_dish / rat:taster: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_holder obj:noodles / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:plating_spider / obj:pot: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- held_vs_holder obj:tomato_1 / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop kitchen / obj:egg_1: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (26)
- prop_prop kitchen / obj:egg_2: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (26)
- prop_prop kitchen / obj:egg_3: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (26)
- prop_prop kitchen / obj:egg_4: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (26)
