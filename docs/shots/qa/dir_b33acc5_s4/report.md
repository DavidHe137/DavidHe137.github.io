# QA audit: dir_b33acc5_s4

- commit: `b33acc5 HEAD`, quality=low, every 4 s over 0-700 s, cams default,counter; runtime 337 s
- **FAIL**: 495 open issue groups (rat_prop 179, needle:rat_sunk 1, obj_float 3, poke:held_vs_surface 10, needle:rat_prop 28, poke:rat_sunk 4, held_vs_surface 29, rat_float 11, rat_sunk 15, held_vs_holder 45, poke:rat_prop 53, rat_rat 41, needle:held_vs_holder 3, needle:held_vs_surface 3, needle:rat_rat 3, poke:obj_float 1, poke:rat_rat 7, prop_prop 25, needle:prop_prop 4, poke:held_vs_holder 6, poke:prop_prop 8, poke:rat_float 2, needle:obj_float 1, poke:no_support 2, no_support 2, rat_stacked 1, poke:rat_stacked 1, rat_overlap 2, poke:rat_overlap 1, poke:audit_stale_skin 2, audit_stale_skin 2); 87 allowlisted
- **DONE gate: NOT MET**: 220 episode failures {"visible >= 10 mm":179,"float/sunk >= 10 mm":23,"prop inside furniture":18}, render 0, page errors 0, director warnings 0, pokes not reacting 0 (full list: [gate_failures.md](gate_failures.md))
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=140,350,560, 82 samples through the break (issues tagged scenario); pokes cracker_2x1@76 platerx1@73 scallion_washx1@78 porter_bx1@27 porter_ax1@81 scorerx1@84 cracker_1x4@89
- contact sheets: [default 0-672](sheet_default_01.jpg) · [counter 0-672](sheet_counter_01.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 362 (plus 227 hidden ones ≥ 1 cm, 765 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | rat_prop | obj:bowl_2 | rat:chopper | 572-636 | 68 / 68 | 38 mm | default,wide | bowl_2 / chopper (thighL) | [crop](episodes/01_rat_prop_obj-bowl_2_rat-chopper_t580.jpg) |
| 2 | needle:rat_sunk | rat:taster | prop:stand_chef | 350-410 | 64 / 64 | 37 mm | default |  / stand_chef_merged_MAT_atlas_2 | [crop](episodes/02_needle-rat_sunk_rat-taster_prop-stand_chef_t410.jpg) |
| 3 | needle:rat_prop | prop:stand_chef | rat:taster | 350-410 | 64 / 64 | 25 mm | default | stand_chef_merged_MAT_atlas_2 / taster (hips) | [crop](episodes/03_needle-rat_prop_prop-stand_chef_rat-taster_t350.jpg) |
| 4 | obj_float | obj:plate_egg |  | 436-696 | 264 / 264 | 12 mm | default |  | [crop](episodes/04_obj_float_obj-plate_egg__t696.jpg) |
| 5 | needle:held_vs_holder | obj:egg_bowl | rat:chef | 350-410 | 60 / 64 | 24 mm | default | egg_bowl / chef (spine_01) | [crop](episodes/05_needle-held_vs_holder_obj-egg_bowl_rat-chef_t386.jpg) |
| 6 | obj_float | obj:scallions |  | 48-60 | 16 / 16 | 46 mm | wide |  | [crop](episodes/06_obj_float_obj-scallions__t60.jpg) |
| 7 | needle:rat_rat | rat:cracker_1 | rat:taster | 350-410 | 60 / 64 | 22 mm | default,wide | cracker_1 / taster (spine_01/handR) | [crop](episodes/07_needle-rat_rat_rat-cracker_1_rat-taster_t406.jpg) |
| 8 | needle:held_vs_surface | kitchen | obj:ladle | 564-620 | 60 / 60 | 21 mm | default | kitchen_cabinets / dyn_ladle_merged_MAT_atlas_2 | [crop](episodes/08_needle-held_vs_surface_kitchen_obj-ladle_t620.jpg) |
| 9 | poke:rat_sunk | rat:blancher | prop:props_glass_merged | 90-91 | 8 / 5 | 50 mm | wide,default |  / props_glass_merged | [crop](episodes/09_poke-rat_sunk_rat-blancher_prop-props_glass_merged_t90.4.jpg) |
| 10 | needle:rat_prop | obj:oil_dish | rat:cracker_1 | 350-410 | 60 / 64 | 17 mm | default | oil_dish / cracker_1 (shinL) | [crop](episodes/10_needle-rat_prop_obj-oil_dish_rat-cracker_1_t398.jpg) |
| 11 | rat_sunk | rat:chopper | obj:recipe_card | 656-656 | 4 / 4 | 54 mm | default,counter,wide |  / recipe_card | [crop](episodes/11_rat_sunk_rat-chopper_obj-recipe_card_t656.jpg) |
| 12 | needle:rat_rat | rat:chef | rat:chopper | 354-410 | 60 / 60 | 13 mm | default,wide | chef / chopper (thighR/upper_armL) | [crop](episodes/12_needle-rat_rat_rat-chef_rat-chopper_t394.jpg) |
| 13 | needle:obj_float | obj:plate_egg |  | 560-620 | 64 / 64 | 12 mm | default |  | [crop](episodes/13_needle-obj_float_obj-plate_egg__t620.jpg) |
| 14 | held_vs_holder | obj:bowl_1 | rat:scallion_wash | 596-600 | 8 / 8 | 33 mm | default,wide | bowl_1 / scallion_wash (upper_armR) | [crop](episodes/14_held_vs_holder_obj-bowl_1_rat-scallion_wash_t600.jpg) |
| 15 | rat_prop | obj:bowl_1 | rat:scallion_cut | 572-592 | 20 / 24 | 20 mm | default,wide | bowl_1 / scallion_cut (thighR) | [crop](episodes/15_rat_prop_obj-bowl_1_rat-scallion_cut_t588.jpg) |
| 16 | poke:rat_rat | rat:cracker_1 | rat:cracker_2 | 80.5-86.5 | 20 / 10 | 20 mm | counter,wide,default | cracker_1 / cracker_2 (hips/head) | [crop](episodes/16_poke-rat_rat_rat-cracker_1_rat-cracker_2_t86.5.jpg) |
| 17 | rat_sunk | rat:peeler_1 | obj:tomato_3 | 260-260 | 4 / 4 | 44 mm | default,wide |  / tom_blanched_skin | [crop](episodes/17_rat_sunk_rat-peeler_1_obj-tomato_3_t260.jpg) |
| 18 | poke:rat_sunk | rat:noodle_cook | obj:tomato_3 | 79.5-79.5 | 4 / 4 | 42 mm | counter |  / tom_scored_skin | [crop](episodes/18_poke-rat_sunk_rat-noodle_cook_obj-tomato_3_t79.5.jpg) |
| 19 | rat_sunk | rat:cracker_1 | obj:towel | 40-40 | 4 / 4 | 41 mm | wide |  | [crop](episodes/19_rat_sunk_rat-cracker_1_obj-towel_t40.jpg) |
| 20 | rat_prop | kitchen | rat:noodle_cook | 4-8 | 8 / 8 | 28 mm | default,wide | kitchen_cabinets / noodle_cook (tail_03) | [crop](episodes/20_rat_prop_kitchen_rat-noodle_cook_t8.jpg) |
| 21 | rat_prop | kitchen | rat:blancher | 252-572 | 8 / 324 | 28 mm | default,wide | kitchen_cabinets / blancher (tail_11) | [crop](episodes/21_rat_prop_kitchen_rat-blancher_t572.jpg) |
| 22 | rat_prop | obj:bowl_1 | rat:scallion_cut | 492-500 | 12 / 12 | 23 mm | default,counter,wide | bowl_1 / scallion_cut (hips) | [crop](episodes/22_rat_prop_obj-bowl_1_rat-scallion_cut_t492.jpg) |
| 23 | needle:rat_prop | kitchen | rat:seasoner | 144-200 | 56 / 60 | 10 mm | default,counter,wide | kitchen_cabinets / seasoner (ear_01L) | [crop](episodes/23_needle-rat_prop_kitchen_rat-seasoner_t176.jpg) |
| 24 | poke:prop_prop | kitchen | obj:plating_spider | 89.4-95.5 | 24 / 10.1 | 15 mm | default,wide | kitchen_wall / spider_basket | [crop](episodes/24_poke-prop_prop_kitchen_obj-plating_spider_t91.jpg) |
| 25 | rat_rat | rat:porter_a | rat:porter_b | 4-20 | 12 / 20 | 21 mm | default,wide | porter_a / porter_b (spine_02/tail_03) | [crop](episodes/25_rat_rat_rat-porter_a_rat-porter_b_t12.jpg) |
| 26 | poke:rat_prop | misc:letterboard | rat:chopper | 77-94.5 | 52 / 21.5 | 10 mm | counter,wide,default | ? / chopper (head) | [crop](episodes/26_poke-rat_prop_misc-letterboard_rat-chopper_t94.5.jpg) |
| 27 | rat_rat | rat:cracker_1 | rat:taster | 88-92 | 8 / 8 | 25 mm | default,wide | cracker_1 / taster (ear_01R/hips) | [crop](episodes/27_rat_rat_rat-cracker_1_rat-taster_t92.jpg) |
| 28 | poke:rat_rat | rat:cracker_1 | rat:taster | 87.5-92 | 8 / 8.5 | 25 mm | default,wide | cracker_1 / taster (ear_01R/hips) | [crop](episodes/28_poke-rat_rat_rat-cracker_1_rat-taster_t92.jpg) |
| 29 | rat_float | rat:porter_a | kitchen | 32-32 | 4 / 4 | 35 mm | default,wide |  / kitchen_cabinets | [crop](episodes/29_rat_float_rat-porter_a_kitchen_t32.jpg) |
| 30 | needle:rat_prop | obj:tasting_spoon | rat:scallion_cut | 350-410 | 64 / 64 | 9 mm | default | tasting_spoon / scallion_cut (thighR) |  |
| 31 | rat_rat | rat:cracker_1 | rat:scallion_cut | 364-376 | 12 / 16 | 19 mm | default,wide | cracker_1 / scallion_cut (tail_01/thighR) | [crop](episodes/30_rat_rat_rat-cracker_1_rat-scallion_cut_t364.jpg) |
| 32 | rat_float | rat:plater | obj:oil_dish | 512-512 | 4 / 4 | 33 mm | default,wide |  | [crop](episodes/31_rat_float_rat-plater_obj-oil_dish_t512.jpg) |
| 33 | rat_rat | rat:peeler_2 | rat:porter_a | 604-624 | 16 / 24 | 17 mm | default,counter,wide | peeler_2 / porter_a (thighL/thighR) | [crop](episodes/32_rat_rat_rat-peeler_2_rat-porter_a_t608.jpg) |
| 34 | rat_prop | obj:tomato_2 | rat:peeler_2 | 224-240 | 12 / 20 | 19 mm | default,counter,wide | tom_peeled_flesh / peeler_2 (forearmR) | [crop](episodes/33_rat_prop_obj-tomato_2_rat-peeler_2_t240.jpg) |
| 35 | rat_prop | kitchen | rat:plater | 576-576 | 4 / 4 | 33 mm | default,wide | kitchen_cabinets / plater (tail_05) | [crop](episodes/34_rat_prop_kitchen_rat-plater_t576.jpg) |
| 36 | rat_rat | rat:chopper | rat:seasoner | 432-440 | 8 / 12 | 23 mm | default,wide | chopper / seasoner (spine_01/ear_01R) | [crop](episodes/35_rat_rat_rat-chopper_rat-seasoner_t440.jpg) |
| 37 | poke:rat_sunk | rat:cracker_2 | obj:egg_2 | 86.5-86.5 | 4 / 4 | 32 mm | default |  / egg_whole | [crop](episodes/36_poke-rat_sunk_rat-cracker_2_obj-egg_2_t86.5.jpg) |
| 38 | rat_rat | rat:cracker_1 | rat:cracker_2 | 136-140 | 8 / 8 | 22 mm | default,counter,wide | cracker_1 / cracker_2 (spine_01/head) | [crop](episodes/37_rat_rat_rat-cracker_1_rat-cracker_2_t140.jpg) |
| 39 | rat_prop | obj:spider | rat:plater | 564-568 | 8 / 8 | 22 mm | default | spider_basket / plater (hips) | [crop](episodes/38_rat_prop_obj-spider_rat-plater_t568.jpg) |
| 40 | rat_prop | obj:bowl_3 | rat:porter_a | 612-612 | 4 / 4 | 30 mm | default | bowl_3 / porter_a (ear_01R) | [crop](episodes/39_rat_prop_obj-bowl_3_rat-porter_a_t612.jpg) |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (tail_03) | depth 28 mm | 61 | 4-8,84-88,104-124,132-140,156,164-176,18… |  |
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (tail_11) | depth 28 mm | 95 | 0,36-40,48-52,104-112,132,152,172,200,22… |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 27 mm | 63 | 0-4,16,96-332 |  |
| rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (head) | depth 33 mm | 24 | 12,28-32,292,304,312,340,348-352,360,368… |  |
| rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (thighL) | depth 38 mm | 18 | 572-636,652 |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 22 mm | 55 | 340-384,392-464,472-564 |  |
| needle:rat_sunk | high | rat:taster | prop:stand_chef |  / stand_chef_merged_MAT_atlas_2 | depth 37 mm | 16 | 350-410 |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 10 | 0-20,48-60 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (thighR) | depth 42 mm | 10 | 404,492-500,572-592 |  |
| poke:held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets / prop_pot_merged_MAT_atlas_2 | depth 32 mm | 11 | 87.5-95.5 |  |
| needle:rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 24 mm | 32 | 350-410,560-620 |  |
| rat_prop | high | kitchen | rat:plater | kitchen_cabinets / plater (tail_05) | depth 33 mm | 7 | 140,424,528-532,560,576,612 |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (footR) | depth 23 mm | 34 | 12,28-32,40,48,60,80,88,96,108,120,128,1… |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter / peeler_1 (footL) | depth 48 mm | 3 | 232,268,624 |  |
| poke:rat_sunk | high | rat:blancher | prop:props_glass_merged |  / props_glass_merged | depth 50 mm | 3 | 90-91 |  |
| held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 50 mm | 2 | 88,388 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (upper_armL) | depth 34 mm | 2 | 368-372 |  |
| rat_float | high | rat:porter_a | kitchen |  / kitchen_cabinets | gap 35 mm | 1 | 32 |  |
| rat_sunk | high | rat:cracker_1 | obj:towel |  | depth 41 mm | 1 | 40 |  |
| held_vs_surface | high | obj:bowl_1 | obj:pot | bowl_1 / prop_pot_merged_MAT_atlas_2 | depth 46 mm | 1 | 88 |  |
| rat_sunk | high | rat:seasoner | obj:salt |  / prop_salt_merged_MAT_atlas_2 | depth 54 mm | 1 | 176 |  |
| rat_sunk | high | rat:peeler_1 | obj:tomato_3 |  / tom_blanched_skin | depth 44 mm | 1 | 260 |  |
| rat_sunk | high | rat:scorer | obj:tomato_3 |  / tom_quartered_3_1 | depth 49 mm | 1 | 308 |  |
| rat_sunk | high | rat:scorer | obj:tomato_1 |  / tom_halved_1_1 | depth 52 mm | 1 | 324 |  |
| rat_sunk | high | rat:chopper | obj:tomato_2 |  / tom_quartered_2_1 | depth 39 mm | 1 | 336 |  |
| rat_float | high | rat:plater | obj:pot |  / prop_pot_merged_MAT_atlas_2 | gap 34 mm | 1 | 432 |  |
| rat_float | high | rat:plater | obj:oil_dish |  | gap 33 mm | 1 | 512 |  |
| rat_sunk | high | rat:peeler_1 | kitchen |  / kitchen_counter | depth 60 mm | 1 | 624 |  |
| rat_prop | high | obj:bowl_1 | rat:blancher | bowl_1 / blancher (ear_01L) | depth 34 mm | 1 | 628 |  |
| rat_sunk | high | rat:chopper | obj:recipe_card |  / recipe_card | depth 54 mm | 1 | 656 |  |
| rat_prop | high | obj:bowl_3 | rat:seasoner | bowl_3 / seasoner (ear_01R) | depth 36 mm | 1 | 684 |  |
| poke:rat_sunk | high | rat:noodle_cook | obj:tomato_3 |  / tom_scored_skin | depth 42 mm | 1 | 79.5 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (upper_armR) | depth 33 mm | 2 | 596-600 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (head) | depth 33 mm | 2 | 27.4-28 |  |
| poke:rat_sunk | high | rat:cracker_2 | obj:egg_2 |  / egg_whole | depth 32 mm | 1 | 86.5 |  |
| held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets / prop_pot_merged_MAT_atlas_2 | depth 31 mm | 4 | 88-100 |  |
| poke:rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (hips) | depth 30 mm | 3 | 84.4-85 |  |
| rat_sunk | high | rat:peeler_2 | prop:prop_letterboard |  / prop_letterboard_merged_MAT_atlas_2 | depth 30 mm | 1 | 596 |  |
| poke:held_vs_surface | high | obj:bowl_1 | obj:pot | bowl_1 / prop_pot_merged_MAT_atlas_2 | depth 30 mm | 2 | 86.5-87.5 |  |
| needle:rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (hips) | depth 25 mm | 16 | 350-410 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (ear_01L) | depth 29 mm | 4 | 392,516,568,676 |  |
| rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (ear_01L) | depth 30 mm | 1 | 568 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (ear_01R) | depth 30 mm | 1 | 612 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (hips/forearmR) | depth 28 mm | 6 | 88-92,340,352-356,436 |  |
| poke:rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (head) | depth 24 mm | 15 | 27.4-28,74-76.5,81.4-90.4,94.5-95.5 |  |
| needle:held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_01) | depth 24 mm | 16 | 350-410 |  |
| needle:held_vs_surface | high | obj:plating_spider | prop:stand_noodle_cook | dyn_spider_merged_MAT_atlas_2 / stand_noodle_cook_body | depth 24 mm | 15 | 354-410 |  |
| obj_float | high | obj:plate_egg |  |  | gap 12 mm | 66 | 436-696 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:noodle_cook | tom_scored_skin / noodle_cook (hips) | depth 27 mm | 5 | 79.5-82 |  |
| needle:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 23 mm | 16 | 140-200 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 12 mm | 47 | 40-64,72-80,88-92,100-132,140,148-164,17… |  |
| needle:rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (hips/finger_4_02R) | depth 22 mm | 16 | 350-410 |  |
| rat_sunk | high | rat:scallion_wash | obj:towel |  | depth 27 mm | 1 | 92 |  |
| poke:rat_sunk | high | rat:scallion_wash | obj:towel |  | depth 27 mm | 1 | 92 |  |
| poke:obj_float | high | obj:spider |  |  | gap 15 mm | 34 | 27.4-30.5,73.4-95.5 |  |
| rat_prop | high | prop:prop_jars | rat:porter_b | prop_jars_merged_FOOD_atlas_5 / porter_b (hips) | depth 26 mm | 1 | 404 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (ear_01R) | depth 25 mm | 3 | 108,192,696 |  |
| rat_prop | high | obj:plating_spider | rat:porter_a | spider_basket / porter_a (thighR) | depth 26 mm | 1 | 384 |  |
| needle:held_vs_surface | high | kitchen | obj:ladle | kitchen_cabinets / dyn_ladle_merged_MAT_atlas_2 | depth 21 mm | 15 | 564-620 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (ear_01R/hips) | depth 25 mm | 2 | 87.5,92 |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 25 mm | 3 | 488,500,524 |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (hips/forearmL) | depth 25 mm | 1 | 428 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged_MAT_atlas_2 / porter_a (hips) | depth 25 mm | 1 | 376 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 85 | 360-696 |  |
| rat_prop | high | obj:spider | rat:noodle_cook | spider_basket / noodle_cook (ear_01L) | depth 25 mm | 1 | 0 |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (footR) | depth 24 mm | 2 | 94.5-95.5 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 23 mm | 4 | 184,228-232,268 |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (ear_01L) | depth 24 mm | 1 | 392 |  |
| obj_float | high | obj:spider |  |  | gap 15 mm | 28 | 0-108 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 276-280 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 9 | 0-4,316-340 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 172 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 256 |  |
| rat_rat | high | rat:chopper | rat:scallion_wash | chopper / scallion_wash (hips/head) | depth 24 mm | 1 | 632 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 24 mm | 2 | 0-4 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 1 | 8 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 1 | 236 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (spine_01/ear_01L) | depth 23 mm | 3 | 348,380,432 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 175 | 0-696 |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (hips/head) | depth 22 mm | 6 | 4-12,20,680,696 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (spine_01/head) | depth 22 mm | 4 | 56,108,136-140 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (tail_14) | depth 10 mm | 40 | 108-128,136-176,184,192-216,224-232,240-… |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 48 | 140-200,350-410,560-620 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (hips) | depth 23 mm | 2 | 80,620 |  |
| held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_whole_skin / scorer (ear_01R) | depth 23 mm | 2 | 16-20 |  |
| held_vs_surface | high | obj:plating_spider | obj:spider | dyn_spider_merged_MAT_atlas_2 / spider_basket | depth 23 mm | 2 | 144,188 |  |
| poke:rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (forearmR) | depth 23 mm | 2 | 80.5,90.4 |  |
| rat_prop | high | obj:dish_greens | rat:porter_a | dish_greens / porter_a (toeL) | depth 23 mm | 1 | 400 |  |
| rat_prop | high | obj:wok_eggs | rat:taster | scrambled_egg / taster (hips) | depth 23 mm | 1 | 428 |  |
| rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (spine_01/ear_01R) | depth 23 mm | 2 | 432,440 |  |
| rat_rat | high | rat:porter_a | rat:scallion_cut | porter_a / scallion_cut (spine_02/hips) | depth 23 mm | 1 | 384 |  |
| rat_prop | high | obj:spider | rat:plater | spider_basket / plater (hips) | depth 22 mm | 4 | 64,504,564-568 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 20 mm | 8 | 112,132-136,152,172-176,196,252 |  |
| rat_prop | high | obj:towel | rat:cracker_1 | towel / cracker_1 (forearmL) | depth 19 mm | 11 | 0-16,32,40,260,320,612-616 |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 87 | 352-696 |  |
| rat_prop | high | obj:tomato_3 | rat:noodle_cook | tom_scored_skin / noodle_cook (hips) | depth 22 mm | 1 | 80 |  |
| rat_prop | high | obj:plating_spider | rat:scallion_cut | spider_basket / scallion_cut (thighR) | depth 22 mm | 1 | 384 |  |
| needle:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (spine_01/head) | depth 22 mm | 1 | 140 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:noodle_cook | tom_scored_skin / noodle_cook (hips) | depth 22 mm | 1 | 79.5 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (ear_01R) | depth 22 mm | 2 | 192-196 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (hips) | depth 22 mm | 3 | 348,360-364 |  |
| rat_rat | high | rat:blancher | rat:taster | blancher / taster (thighR/spine_01) | depth 22 mm | 2 | 28,56 |  |
| poke:rat_rat | high | rat:blancher | rat:taster | blancher / taster (thighR/spine_01) | depth 22 mm | 2 | 28,90.4 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (shinL) | depth 22 mm | 1 | 68 |  |
| poke:held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 6 | 74-77,90.4 |  |
| rat_prop | high | obj:oil_dish | rat:porter_a | oil_dish / porter_a (thighR) | depth 22 mm | 1 | 380 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 21 mm | 4 | 0-12 |  |
| rat_prop | high | obj:oil_dish | rat:scallion_cut | oil_dish / scallion_cut (spine_01) | depth 22 mm | 2 | 396-400 |  |
| rat_prop | high | prop:stand_blancher | rat:porter_b | stand_blancher_body / porter_b (head) | depth 22 mm | 1 | 12 |  |
| needle:rat_prop | high | prop:stand_blancher | rat:plater | stand_blancher_body / plater (tail_14) | depth 21 mm | 4 | 148-152,172,560 |  |
| rat_prop | high | obj:plate_egg | rat:chef | plate_egg / chef (spine_01) | depth 22 mm | 2 | 424,432 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 12 mm | 31 | 0-4,16-20,32,40-44,84,96,108-112,124,140… |  |
| needle:rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (shinL) | depth 17 mm | 16 | 350-410 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (hips) | depth 21 mm | 2 | 94.5-95.5 |  |
| needle:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (finger_4_02R) | depth 10 mm | 34 | 144,152-200,354-358,366-378,402-410,564-… |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 88 | 0-60,408,416-696 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:noodle_cook | tom_scored_skin / noodle_cook (thighL) | depth 21 mm | 2 | 78.4-78.5 |  |
| rat_prop | high | obj:egg_3 | rat:blancher | egg_whole / blancher (hips) | depth 21 mm | 1 | 32 |  |
| rat_prop | high | prop:stand_chef | rat:chef | stand_chef_merged_MAT_atlas_2 / chef (hips) | depth 21 mm | 2 | 432,452 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (hips/head) | depth 20 mm | 5 | 80.5-82,86.5 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (forearmL) | depth 21 mm | 1 | 336 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_01) | depth 21 mm | 2 | 348,356 |  |
| rat_prop | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (spine_01) | depth 21 mm | 1 | 176 |  |
| rat_rat | high | rat:seasoner | rat:taster | seasoner / taster (spine_01/spine_02) | depth 21 mm | 1 | 172 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 2 | 128,144 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (spine_01/ear_01L) | depth 21 mm | 1 | 424 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (head) | depth 21 mm | 1 | 488 |  |
| held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 1 | 76 |  |
| held_vs_surface | high | obj:spider | prop:prop_mug | spider_basket / prop_mug_merged_MAT_atlas_2 | depth 20 mm | 1 | 208 |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 1 | 48 |  |
| rat_float | high | rat:peeler_2 | kitchen |  / kitchen_counter | gap 20 mm | 1 | 600 |  |
| poke:rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (ear_01L/hips) | depth 20 mm | 1 | 27.4 |  |
| held_vs_holder | high | obj:colander | rat:plater | prop_colander_merged_MAT_atlas_2 / plater (shoulderR) | depth 20 mm | 3 | 432-436,480 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (ear_01L) | depth 20 mm | 1 | 8 |  |
| rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (tail_07/spine_02) | depth 20 mm | 1 | 32 |  |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (spine_02) | depth 20 mm | 2 | 304-308 |  |
| rat_rat | high | rat:blancher | rat:plater | blancher / plater (ear_01R/spine_01) | depth 20 mm | 1 | 192 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (tail_01/thighR) | depth 19 mm | 3 | 364,372-376 |  |
| needle:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (thighR) | depth 14 mm | 18 | 350,366-370,390-410,560,576-580,600-620 |  |
| rat_prop | high | prop:prop_candle | rat:noodle_cook | candle_wax / noodle_cook (spine_01) | depth 20 mm | 1 | 84 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (forearmR) | depth 19 mm | 3 | 224,232,240 |  |
| rat_prop | high | obj:oil_dish | rat:seasoner | oil_dish / seasoner (thighL) | depth 20 mm | 1 | 436 |  |
| held_vs_surface | high | obj:bowl_3 | obj:dish_whites | bowl_3 / dish_whites | depth 20 mm | 1 | 392 |  |
| rat_float | high | rat:peeler_1 | kitchen |  / kitchen_counter | gap 20 mm | 1 | 628 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (hips) | depth 18 mm | 5 | 352-356,384,428-432 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_a_merged_MAT_atlas_2 / porter_b (ear_01L) | depth 20 mm | 1 | 40 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (forearmR) | depth 20 mm | 1 | 60 |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 19 mm | 4 | 28-32,40-44 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (tail_01/hips) | depth 19 mm | 1 | 40 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (spine_02) | depth 19 mm | 1 | 384 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 12 mm | 24 | 73.4-95.5 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (thighR) | depth 14 mm | 16 | 348,364,372-376,384-424,436 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (upper_armR) | depth 18 mm | 4 | 24,32-40 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (head) | depth 11 mm | 26 | 0-8,48-60,80-84,152,160,180,196,204,212-… |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (upper_armL/hips) | depth 19 mm | 1 | 392 |  |
| rat_sunk | high | rat:scallion_cut | obj:bowl_1 |  | depth 19 mm | 1 | 404 |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (forearmR) | depth 17 mm | 6 | 16,180,244,408,596-600 |  |
| poke:rat_prop | high | obj:ice_bath | rat:blancher | prop_ice_bath_merged_MAT_atlas_2 / blancher (hips) | depth 17 mm | 6 | 89.4-92 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (hips) | depth 19 mm | 2 | 372-376 |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (toeR) | depth 14 mm | 16 | 4,96,136,292,380-384,392,448-452,484,492… |  |
| poke:rat_prop | high | obj:carton | rat:blancher | carton / blancher (hips) | depth 18 mm | 4 | 83.5-85 |  |
| rat_rat | high | rat:plater | rat:seasoner | plater / seasoner (head/tail_05) | depth 18 mm | 3 | 424,528-532 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 27.4-30.5,73.4-95.5 |  |
| poke:rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (ear_01L) | depth 18 mm | 3 | 27.4-30.5 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_halved_1_1 / scorer (ear_01R) | depth 18 mm | 2 | 40,324 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 4 | 24,32-40 |  |
| held_vs_holder | high | obj:dish_whites | rat:taster | dish_whites / taster (forearmR) | depth 19 mm | 1 | 396 |  |
| rat_prop | high | obj:compost | rat:noodle_cook | compost_bowl / noodle_cook (shoulderR) | depth 19 mm | 1 | 608 |  |
| poke:rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (ear_01R) | depth 18 mm | 3 | 27.4-30.5 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 2 | 0-4 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (thighL) | depth 17 mm | 6 | 292-308,324 |  |
| prop_prop | high | kitchen | obj:noodle_clump_3 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 18 mm | 1 | 460 |  |
| poke:rat_float | high | rat:noodle_cook | kitchen |  / kitchen_counter | gap 18 mm | 1 | 76.5 |  |
| poke:rat_prop | high | obj:pot | rat:peeler_2 | prop_pot_merged_MAT_atlas_2 / peeler_2 (shoulderR) | depth 17 mm | 4 | 75.5-77 |  |
| held_vs_holder | high | obj:oil_dish | rat:chef | oil_dish / chef (head) | depth 18 mm | 1 | 344 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (head) | depth 17 mm | 3 | 128-132,160 |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (hips) | depth 16 mm | 8 | 340-344,356,368-372,408-416 |  |
| rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (hips) | depth 18 mm | 2 | 220,260 |  |
| poke:held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 2 | 29.5-30.5 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (spine_02) | depth 18 mm | 1 | 260 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (spine_01) | depth 18 mm | 1 | 288 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (ear_01L) | depth 17 mm | 4 | 24,32-40 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (toeL) | depth 17 mm | 3 | 424-432 |  |
| needle:rat_rat | high | rat:chef | rat:chopper | chef / chopper (thighR/upper_armL) | depth 13 mm | 15 | 354-410 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (head) | depth 17 mm | 2 | 432-436 |  |
| rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (spine_02/ear_01R) | depth 18 mm | 1 | 32 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (shinR) | depth 18 mm | 1 | 96 |  |
| rat_prop | high | obj:plate_egg | rat:porter_a | plate_egg / porter_a (spine_02) | depth 18 mm | 1 | 380 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (thighL/thighR) | depth 17 mm | 4 | 604-608,616,624 |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_cabinets | depth 17 mm | 2 | 12,380 |  |
| held_vs_holder | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01R) | depth 18 mm | 1 | 156 |  |
| rat_rat | high | rat:chef | rat:chopper | chef / chopper (head/head) | depth 13 mm | 13 | 376,404-416,460,484,492,500,520,536,544,… |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (spine_01/toeR) | depth 17 mm | 1 | 624 |  |
| poke:rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_cracked / cracker_2 (tail_05) | depth 16 mm | 4 | 78.5,86.5-87.5,92.4 |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_counter | gap 17 mm | 1 | 568 |  |
| needle:obj_float | high | obj:plate_egg |  |  | gap 12 mm | 16 | 560-620 |  |
| rat_prop | high | prop:stand_blancher | rat:plater | stand_blancher_body / plater (ear_01R) | depth 17 mm | 3 | 500,560,568 |  |
| poke:rat_prop | high | obj:pot | rat:scorer | prop_pot_merged_MAT_atlas_2 / scorer (hips) | depth 16 mm | 6 | 76.4-79.5 |  |
| rat_rat | high | rat:peeler_1 | rat:plater | peeler_1 / plater (head/shoulderR) | depth 17 mm | 2 | 428,480 |  |
| held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 17 mm | 1 | 88 |  |
| poke:rat_prop | high | prop:prop_board | rat:noodle_cook | prop_board_merged_MAT_atlas_2 / noodle_cook (footL) | depth 16 mm | 3 | 76.4-77 |  |
| rat_prop | high | obj:carton | rat:chopper | carton / chopper (ear_01R) | depth 17 mm | 1 | 324 |  |
| rat_prop | high | obj:carton | rat:blancher | carton / blancher (shinL) | depth 17 mm | 2 | 32,84 |  |
| rat_prop | high | obj:wok_eggs | rat:porter_a | scrambled_egg / porter_a (spine_01) | depth 17 mm | 1 | 380 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_scored_skin / chopper (forearmL) | depth 16 mm | 2 | 40,52 |  |
| rat_prop | high | prop:prop_mug | rat:porter_a | prop_mug_merged_MAT_atlas_2 / porter_a (spine_01) | depth 17 mm | 1 | 300 |  |
| rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (thighL/upper_armL) | depth 17 mm | 1 | 620 |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (thighR) | depth 16 mm | 4 | 344,356-364 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 12 mm | 16 | 140-200 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (footR) | depth 16 mm | 2 | 96,580 |  |
| needle:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 32 | 350-410,560-620 |  |
| poke:rat_prop | high | obj:brush | rat:scorer | brush / scorer (thighR) | depth 17 mm | 1 | 29.5 |  |
| poke:held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 16 mm | 2 | 86.5-87.5 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (hips) | depth 16 mm | 2 | 16-20 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (hips) | depth 16 mm | 2 | 384-388 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (chest) | depth 16 mm | 2 | 172,184 |  |
| poke:rat_prop | high | obj:egg_4 | rat:porter_b | egg_whole / porter_b (forearmR) | depth 16 mm | 1 | 27.4 |  |
| poke:rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (thighR) | depth 16 mm | 2 | 27.4-28 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (shoulderL) | depth 16 mm | 1 | 212 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 15 mm | 3 | 40,52,336 |  |
| held_vs_surface | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_halved_1_1 | depth 16 mm | 1 | 312 |  |
| needle:held_vs_surface | high | kitchen | obj:plating_spider | kitchen_cabinets / spider_basket | depth 11 mm | 16 | 350-410 |  |
| poke:rat_prop | high | obj:pot | rat:peeler_1 | prop_pot_merged_MAT_atlas_2 / peeler_1 (chest) | depth 15 mm | 2 | 73.4-74 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (shinL) | depth 16 mm | 1 | 448 |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (thighL) | depth 15 mm | 4 | 48,92,396,684 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 8 mm | 24 | 116-124,140,156,164,172-176,184,192-212,… |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 11 mm | 15 | 80.5-85,89.4-95.5 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (spine_02) | depth 15 mm | 2 | 100-104 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (head) | depth 15 mm | 2 | 384,424 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_a | cracker_1 / porter_a (head/finger_4_02L) | depth 16 mm | 1 | 380 |  |
| rat_prop | high | obj:recipe_card | rat:chopper | recipe_card / chopper (spine_02) | depth 15 mm | 1 | 656 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (hips) | depth 15 mm | 2 | 312-316 |  |
| rat_rat | high | rat:plater | rat:scorer | plater / scorer (thighL/tail_05) | depth 15 mm | 2 | 476,488 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (toeL) | depth 15 mm | 2 | 492-496 |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_wash | dish_whites / scallion_wash (footR) | depth 15 mm | 1 | 91 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 28 | 112-120,128-144,152-168,176-184,192-204,… |  |
| needle:rat_prop | high | kitchen | rat:plater | kitchen_cabinets / plater (tail_08) | depth 10 mm | 17 | 140,560-620 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (tail_13/spine_01) | depth 15 mm | 1 | 8 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_a | prop_garlic_merged_FOOD_atlas_6 / porter_a (head) | depth 15 mm | 2 | 392,620 |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (head) | depth 15 mm | 2 | 29.5-30.5 |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (ear_01R) | depth 12 mm | 10 | 156,240,252-260,320,328,612-616,696 |  |
| rat_float | high | rat:chef | kitchen |  / kitchen_counter | gap 15 mm | 1 | 432 |  |
| needle:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 9 mm | 17 | 140-200,560 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_14) | depth 13 mm | 7 | 4-16,24,32,40 |  |
| held_vs_surface | high | kitchen | obj:bowl_1 | kitchen_counter / bowl_1 | depth 15 mm | 1 | 624 |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_counter | gap 15 mm | 1 | 680 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:cracker_2 | tom_scored_skin / cracker_2 (thighL) | depth 15 mm | 1 | 94.5 |  |
| rat_prop | high | obj:tomato_3 | rat:cracker_2 | tom_scored_skin / cracker_2 (thighL) | depth 15 mm | 1 | 148 |  |
| held_vs_surface | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 14 mm | 2 | 604,616 |  |
| poke:rat_prop | high | obj:egg_2 | rat:porter_b | egg_whole / porter_b (spine_01) | depth 14 mm | 1 | 27.4 |  |
| poke:held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 13 mm | 4 | 27.4-30.5 |  |
| rat_prop | high | obj:tomato_3 | rat:scorer | tom_quartered_3_1 / scorer (spine_02) | depth 14 mm | 2 | 300,308 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (ear_01L) | depth 10 mm | 14 | 36-40,68,92,104,112,124,136-144,192,252,… |  |
| needle:rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (tail_14) | depth 11 mm | 11 | 140,160-188,196-200 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (tail_01) | depth 13 mm | 4 | 8,16,296,336 |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged_MAT_atlas_2 / porter_a (footR) | depth 14 mm | 2 | 396,624 |  |
| poke:held_vs_holder | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (head) | depth 12 mm | 8 | 82-89.4 |  |
| rat_prop | high | obj:pot | rat:peeler_1 | prop_pot_merged_MAT_atlas_2 / peeler_1 (chest) | depth 14 mm | 1 | 72 |  |
| rat_prop | high | obj:pot | rat:scallion_cut | prop_pot_merged_MAT_atlas_2 / scallion_cut (spine_02) | depth 14 mm | 1 | 380 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 13 | 77,81.4-94.5 |  |
| needle:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (spine_01) | depth 9 mm | 15 | 144-200 |  |
| rat_prop | high | obj:colander | rat:peeler_1 | prop_colander_merged_MAT_atlas_2 / peeler_1 (head) | depth 14 mm | 1 | 480 |  |
| rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (upper_armL/hips) | depth 14 mm | 1 | 520 |  |
| needle:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (tail_01) | depth 9 mm | 16 | 140-200 |  |
| needle:prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 16 | 560-620 |  |
| rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 14 mm | 1 | 612 |  |
| poke:rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 14 mm | 1 | 91.4 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (thighR) | depth 9 mm | 16 | 350-410 |  |
| rat_float | high | rat:plater | kitchen |  / kitchen_counter | gap 13 mm | 1 | 568 |  |
| poke:rat_prop | high | obj:towel | rat:scallion_wash | towel / scallion_wash (spine_02) | depth 13 mm | 3 | 75.5,92-92.4 |  |
| rat_prop | high | obj:compost | rat:blancher | compost_bowl / blancher (spine_02) | depth 13 mm | 2 | 124,168 |  |
| rat_rat | high | rat:blancher | rat:seasoner | blancher / seasoner (hips/head) | depth 13 mm | 2 | 204,628 |  |
| poke:rat_prop | high | prop:prop_candle | rat:noodle_cook | candle_wax / noodle_cook (spine_01) | depth 13 mm | 2 | 84.4-84.5 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (shinR/spine_01) | depth 13 mm | 1 | 44 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_halved_1_1 / chopper (ear_01R) | depth 13 mm | 1 | 336 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (thighR) | depth 13 mm | 3 | 196-200,284 |  |
| prop_prop | high | kitchen | obj:plating_spider | kitchen_counter / spider_basket | depth 13 mm | 1 | 96 |  |
| rat_sunk | high | rat:porter_a | obj:wok |  / prop_wok_merged_MAT_atlas_2 | depth 13 mm | 1 | 376 |  |
| rat_prop | high | obj:wok_eggs | rat:chef | scrambled_egg / chef (spine_02) | depth 13 mm | 1 | 424 |  |
| needle:rat_prop | high | obj:tomato_1 | rat:plater | tom_scored_skin / plater (tail_11) | depth 11 mm | 8 | 160-168,176,188-200 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / spider_basket | depth 12 mm | 4 | 340,348-352,360 |  |
| rat_float | high | rat:taster | prop:stand_chef |  / stand_chef_merged_MAT_atlas_2 | gap 13 mm | 1 | 380 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 13 mm | 2 | 224-228 |  |
| held_vs_holder | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (forearmL) | depth 13 mm | 2 | 600,624 |  |
| rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (thighR) | depth 10 mm | 9 | 0,40-44,288,296,340,396,412,424 |  |
| rat_rat | high | rat:scallion_cut | rat:taster | scallion_cut / taster (head/ear_01R) | depth 12 mm | 2 | 576,608 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 2 | 608-612 |  |
| rat_prop | high | obj:towel | rat:scallion_wash | towel / scallion_wash (spine_02) | depth 13 mm | 1 | 92 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_peeling_skin / peeler_1 (head) | depth 13 mm | 1 | 224 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:blancher | tasting_spoon / blancher (thighR) | depth 13 mm | 1 | 91 |  |
| needle:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_11) | depth 12 mm | 4 | 156,164,188-192 |  |
| rat_prop | high | obj:pot | rat:cracker_1 | prop_pot_merged_MAT_atlas_2 / cracker_1 (hips) | depth 13 mm | 1 | 84 |  |
| rat_prop | high | prop:prop_crock | rat:porter_b | prop_crock_merged_MAT_atlas_2 / porter_b (head) | depth 13 mm | 1 | 396 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_b | egg_bowl / porter_b (head) | depth 12 mm | 3 | 316-320,328 |  |
| rat_rat | high | rat:cracker_1 | rat:plater | cracker_1 / plater (shoulderR/forearmL) | depth 12 mm | 2 | 456,476 |  |
| rat_prop | high | obj:oil_dish | rat:porter_b | oil_dish / porter_b (tail_11) | depth 13 mm | 1 | 4 |  |
| rat_prop | high | prop:stand_porters_group | rat:plater | stand_porter_b_merged_MAT_atlas_2 / plater (thighR) | depth 13 mm | 1 | 484 |  |
| rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged_MAT_atlas_2 / seasoner (spine_01) | depth 12 mm | 3 | 172,424-428 |  |
| rat_sunk | high | rat:porter_a | obj:noodles |  | depth 12 mm | 1 | 320 |  |
| rat_float | high | rat:scallion_cut | kitchen |  / kitchen_counter | gap 12 mm | 1 | 332 |  |
| rat_rat | high | rat:chopper | rat:taster | chopper / taster (tail_13/spine_01) | depth 12 mm | 1 | 400 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 11 mm | 6 | 380,392,400,420-424,432 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (head) | depth 12 mm | 1 | 104 |  |
| poke:held_vs_holder | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (head) | depth 11 mm | 3 | 74-75.5,87.5 |  |
| rat_prop | high | obj:pot | rat:peeler_2 | prop_pot_merged_MAT_atlas_2 / peeler_2 (head) | depth 12 mm | 1 | 76 |  |
| rat_prop | high | prop:stand_chef | rat:porter_a | stand_chef_merged_MAT_atlas_2 / porter_a (thighL) | depth 12 mm | 1 | 380 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (ear_01L) | depth 11 mm | 2 | 288,308 |  |
| held_vs_holder | high | obj:scallions | rat:scallion_wash | scal_whole_leaves / scallion_wash (head) | depth 12 mm | 1 | 44 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (upper_armR) | depth 11 mm | 2 | 132,140 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (thighL/thighR) | depth 12 mm | 1 | 36 |  |
| poke:prop_prop | high | obj:egg_1 | prop:prop_pepper | egg_whole / prop_pepper_merged_MAT_atlas_2 | depth 12 mm | 1 | 27.4 |  |
| poke:rat_prop | high | obj:pot | rat:cracker_1 | prop_pot_merged_MAT_atlas_2 / cracker_1 (hips) | depth 11 mm | 3 | 84.4-85 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 1 | 300 |  |
| rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (hips/head) | depth 11 mm | 1 | 572 |  |
| needle:rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (upper_armR) | depth 11 mm | 1 | 140 |  |
| needle:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (tail_03) | depth 6 mm | 16 | 140-200 |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (tail_01) | depth 11 mm | 3 | 248,444-448 |  |
| held_vs_surface | high | obj:tomato_1 | obj:tomato_2 | tom_halved_1_1 / tom_quartered_0_2 | depth 11 mm | 1 | 336 |  |
| rat_prop | high | obj:egg_bowl | rat:scallion_cut | egg_bowl / scallion_cut (head) | depth 11 mm | 1 | 340 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_FOOD_atlas_16 / porter_b (thighL) | depth 11 mm | 1 | 400 |  |
| poke:rat_prop | high | obj:towel | rat:cracker_1 | towel / cracker_1 (forearmL) | depth 11 mm | 2 | 29.5-30.5 |  |
| prop_prop | high | kitchen | obj:egg_4 | kitchen_cabinets / egg_whole | depth 11 mm | 1 | 28 |  |
| needle:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 4 | 140,156,188-192 |  |
| rat_rat | high | rat:chopper | rat:porter_a | chopper / porter_a (thighR/thighL) | depth 11 mm | 1 | 596 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (spine_01) | depth 10 mm | 2 | 92-92.4 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (shoulderR) | depth 9 mm | 5 | 304-308,316,616-620 |  |
| rat_prop | high | obj:scallions | rat:scallion_cut | scal_whole_band / scallion_cut (spine_02) | depth 11 mm | 1 | 64 |  |
| rat_prop | high | obj:bowl_2 | rat:cracker_1 | bowl_2 / cracker_1 (shinL) | depth 11 mm | 1 | 456 |  |
| poke:prop_prop | high | kitchen | obj:egg_3 | kitchen_cabinets / egg_whole | depth 10 mm | 4 | 27.4-30.5 |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (neck) | depth 10 mm | 2 | 81.5-82 |  |
| rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (tail_05/thighR) | depth 11 mm | 1 | 288 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (head/ear_01L) | depth 11 mm | 1 | 580 |  |
| poke:prop_prop | high | kitchen | obj:egg_4 | kitchen_cabinets / egg_whole | depth 10 mm | 1 | 28 |  |
| prop_prop | high | kitchen | obj:egg_3 | kitchen_cabinets / egg_whole | depth 10 mm | 1 | 28 |  |
| rat_prop | high | prop:stand_ladle | rat:plater | stand_ladle_body / plater (finger_2_02R) | depth 10 mm | 1 | 536 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (tail_01) | depth 10 mm | 1 | 444 |  |
| rat_prop | high | misc:letterboard | rat:peeler_2 | ? / peeler_2 (toeR) | depth 10 mm | 1 | 596 |  |
| needle:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 16 | 560-620 |  |
| needle:rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (toeL) | depth 5 mm | 15 | 354-410 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (head/head) | depth 10 mm | 2 | 73.4-74 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (thighR) | depth 9 mm | 5 | 340,352-360,368 |  |
| rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (upper_armL/thighL) | depth 10 mm | 1 | 328 |  |
| rat_prop | high | prop:stand_reader | rat:scallion_cut | stand_reader_merged_MAT_atlas_2 / scallion_cut (tail_02) | depth 10 mm | 1 | 504 |  |
| held_vs_surface | high | obj:bowl_1 | obj:bowl_2 | bowl_1 / bowl_2 | depth 10 mm | 1 | 628 |  |
| held_vs_surface | high | obj:scallions | prop:stand_porters_group | scal_whole_leaves / stand_porter_a_merged_MAT_atlas_2 | depth 9 mm | 2 | 40-44 |  |
| rat_prop | high | misc:posters | rat:porter_a | ? / porter_a (ear_01R) | depth 9 mm | 3 | 292,304,312 |  |
| poke:held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 9 mm | 2 | 27.4-28 |  |
| held_vs_surface | high | obj:bowl_1 | obj:dish_greens | bowl_1 / dish_greens | depth 10 mm | 1 | 500 |  |
| poke:rat_prop | high | obj:spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 7 mm | 7 | 29.5-30.5,83.5,90-91.4 |  |
| poke:prop_prop | high | kitchen | obj:egg_1 | kitchen_cabinets / egg_whole | depth 9 mm | 3 | 28-30.5 |  |
| prop_prop | high | kitchen | obj:egg_1 | kitchen_cabinets / egg_whole | depth 9 mm | 1 | 28 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_10) | depth 9 mm | 1 | 36 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 8 mm | 6 | 0-20 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (shinL) | depth 6 mm | 12 | 460,476,488,496-516,524,544,560 |  |
| rat_rat | high | rat:peeler_1 | rat:scallion_cut | peeler_1 / scallion_cut (thighL/spine_02) | depth 9 mm | 1 | 592 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (ear_01L) | depth 9 mm | 2 | 324-328 |  |
| held_vs_surface | high | misc:posters | obj:ladle | ? / dyn_ladle_merged_MAT_atlas_2 | depth 9 mm | 2 | 528-532 |  |
| needle:held_vs_holder | high | obj:ladle | rat:plater | dyn_ladle_merged_MAT_atlas_2 / plater (head) | depth 7 mm | 6 | 560,568-576,600-604 |  |
| held_vs_surface | high | kitchen | obj:carton | kitchen_cabinets / carton | depth 9 mm | 1 | 28 |  |
| rat_prop | high | obj:paring_knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (hips) | depth 9 mm | 1 | 48 |  |
| poke:rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (upper_armL) | depth 9 mm | 1 | 27.4 |  |
| rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_a_merged_MAT_atlas_2 / noodle_cook (thighL) | depth 9 mm | 2 | 16,64 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 6 | 0-20 |  |
| needle:rat_prop | high | obj:spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (forearmL) | depth 6 mm | 11 | 572-592,600-604,612-620 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 9 mm | 1 | 28 |  |
| rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (toeR) | depth 9 mm | 1 | 28 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footR) | depth 6 mm | 9 | 452,484,492,500,508,544,556,564,628 |  |
| poke:held_vs_surface | high | kitchen | obj:carton | kitchen_cabinets / carton | depth 8 mm | 2 | 27.4-28 |  |
| rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (spine_02) | depth 9 mm | 1 | 40 |  |
| rat_prop | high | prop:prop_garlic | rat:chopper | prop_garlic_merged_FOOD_atlas_6 / chopper (thighL) | depth 9 mm | 1 | 44 |  |
| rat_prop | high | prop:prop_board | rat:porter_b | prop_board_merged_MAT_atlas_2 / porter_b (finger_4_02L) | depth 9 mm | 1 | 568 |  |
| poke:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 10 | 29.5,75.5-79.5,84.4-84.5,93-95.5 |  |
| rat_prop | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (head) | depth 8 mm | 3 | 484,512,532 |  |
| needle:rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (spine_01) | depth 8 mm | 2 | 394,604 |  |
| poke:held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 4 | 27.4-30.5 |  |
| rat_prop | high | obj:scallions | rat:seasoner | scal_whole_leaves / seasoner (head) | depth 9 mm | 1 | 36 |  |
| rat_prop | high | obj:towel | rat:blancher | towel / blancher (thighL) | depth 9 mm | 1 | 64 |  |
| rat_prop | high | obj:recipe_card | rat:peeler_1 | recipe_card / peeler_1 (neck) | depth 9 mm | 1 | 632 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (footL) | depth 8 mm | 3 | 96,356,480 |  |
| held_vs_holder | high | obj:ladle | rat:plater | dyn_ladle_merged_MAT_atlas_2 / plater (head) | depth 7 mm | 4 | 528-536,560 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 6 | 0-20 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 8 mm | 1 | 112 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 3 | 24-32 |  |
| rat_prop | high | obj:towel | rat:scallion_cut | towel / scallion_cut (tail_01) | depth 8 mm | 1 | 72 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 8 mm | 1 | 296 |  |
| rat_prop | high | obj:egg_1 | rat:blancher | egg_whole / blancher (ear_01R) | depth 8 mm | 1 | 32 |  |
| poke:rat_prop | high | obj:egg_1 | rat:porter_b | egg_whole / porter_b (thighR) | depth 8 mm | 2 | 27.4-28 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_25 / peeler_1 (head) | depth 8 mm | 1 | 264 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 8 mm | 1 | 264 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (thighR) | depth 8 mm | 2 | 308,652 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (toeR) | depth 8 mm | 1 | 124 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (upper_armL) | depth 8 mm | 1 | 86.5 |  |
| poke:prop_prop | high | misc:posters | obj:plating_spider | ? / spider_basket | depth 8 mm | 1 | 89.4 |  |
| rat_prop | high | obj:wok | rat:plater | prop_wok_merged_MAT_atlas_2 / plater (tail_02) | depth 7 mm | 2 | 520,536 |  |
| held_vs_surface | high | obj:carton | obj:egg_1 | carton / egg_whole | depth 8 mm | 1 | 48 |  |
| poke:rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (hips) | depth 8 mm | 1 | 83.5 |  |
| poke:rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01L) | depth 8 mm | 1 | 83.5 |  |
| rat_prop | high | obj:colander | rat:scorer | colander_body / scorer (head) | depth 8 mm | 1 | 436 |  |
| rat_prop | high | prop:stand_reader | rat:peeler_1 | stand_reader_merged_MAT_atlas_2 / peeler_1 (thighR) | depth 8 mm | 1 | 592 |  |
| rat_prop | high | prop:prop_mug | rat:scallion_cut | prop_mug_merged_MAT_atlas_2 / scallion_cut (forearmR) | depth 8 mm | 1 | 676 |  |
| prop_prop | high | obj:noodles | prop:prop_dish_rack | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_dish_rack_merged_MAT_atlas_2 | depth 7 mm | 2 | 404-408 |  |
| held_vs_surface | high | obj:carton | obj:ice_bath | carton / prop_ice_bath_merged_MAT_atlas_2 | depth 7 mm | 1 | 36 |  |
| poke:held_vs_surface | high | misc:posters | obj:pot | ? / prop_pot_merged_MAT_atlas_2 | depth 7 mm | 1 | 86.5 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 7 mm | 3 | 492,516,528 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_25 / peeler_1 (head) | depth 7 mm | 1 | 264 |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (ear_01R) | depth 7 mm | 1 | 336 |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (thighR/finger_1_02R) | depth 7 mm | 1 | 608 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (head) | depth 7 mm | 3 | 0,92,636 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_quartered_1_1 | depth 6 mm | 4 | 324-336 |  |
| rat_prop | high | obj:egg_1 | rat:porter_b | egg_whole / porter_b (toeR) | depth 7 mm | 1 | 28 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 6 mm | 3 | 89.4-90.4 |  |
| held_vs_holder | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (thighR) | depth 7 mm | 2 | 68,88 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 1 | 188 |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (tail_14) | depth 6 mm | 3 | 24,196,312 |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (toeL) | depth 6 mm | 3 | 20,312,324 |  |
| rat_prop | high | obj:ice_bath | rat:blancher | prop_ice_bath_merged_MAT_atlas_2 / blancher (tail_01) | depth 7 mm | 1 | 92 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (thighL) | depth 6 mm | 3 | 348,356,428 |  |
| held_vs_holder | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (upper_armR) | depth 6 mm | 2 | 84-88 |  |
| needle:rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (tail_08) | depth 6 mm | 2 | 608-612 |  |
| rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (tail_08) | depth 6 mm | 1 | 64 |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (thighL) | depth 6 mm | 1 | 52 |  |
| needle:rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (tail_10) | depth 5 mm | 4 | 580,588,600-604 |  |
| needle:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (tail_01) | depth 5 mm | 5 | 584-588,600-604,616 |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 6 mm | 2 | 340,352 |  |
| poke:rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_13) | depth 6 mm | 2 | 29.5-30.5 |  |
| rat_prop | high | obj:ice_bath | rat:plater | prop_ice_bath_merged_MAT_atlas_2 / plater (spine_01) | depth 6 mm | 1 | 516 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 6 | 316-336 |  |
| poke:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 4 | 27.4-30.5 |  |
| rat_prop | high | obj:wok_spoon | rat:seasoner | spoon / seasoner (upper_armL) | depth 5 mm | 3 | 568-572,580 |  |
| rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (tail_10) | depth 6 mm | 1 | 36 |  |
| rat_rat | high | rat:chopper | rat:peeler_2 | chopper / peeler_2 (tail_08/thighL) | depth 6 mm | 1 | 296 |  |
| held_vs_holder | high | obj:wok_spoon | rat:taster | spoon / taster (upper_armR) | depth 6 mm | 1 | 436 |  |
| rat_prop | high | obj:egg_3 | rat:scorer | egg_whole / scorer (tail_08) | depth 6 mm | 2 | 304-308 |  |
| held_vs_holder | high | obj:plating_spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 6 mm | 2 | 464-468 |  |
| poke:rat_prop | high | obj:egg_3 | rat:porter_b | egg_whole / porter_b (forearmR) | depth 6 mm | 1 | 28 |  |
| needle:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 1 | 140 |  |
| rat_prop | high | prop:prop_board | rat:scallion_wash | prop_board_merged_MAT_atlas_2 / scallion_wash (tail_03) | depth 6 mm | 1 | 624 |  |
| held_vs_surface | high | kitchen | obj:bowl_2 | kitchen_cabinets / bowl_2 | depth 6 mm | 1 | 656 |  |
| rat_prop | high | obj:egg_3 | rat:porter_b | egg_whole / porter_b (forearmR) | depth 5 mm | 1 | 28 |  |
| held_vs_surface | high | obj:scallions | prop:prop_dish_rack | scal_whole_leaves / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 1 | 40 |  |
| rat_prop | high | obj:egg_1 | rat:chopper | egg_cracked / chopper (tail_14) | depth 5 mm | 1 | 336 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (footL) | depth 5 mm | 1 | 91.4 |  |
| poke:rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (footR/footR) | depth 5 mm | 1 | 92.4 |  |
| poke:held_vs_surface | high | obj:pot | obj:salt | prop_pot_merged_MAT_atlas_2 / prop_salt_merged_FOOD_atlas_6 | depth 5 mm | 2 | 91-92.4 |  |
| rat_prop | high | obj:tomato_2 | rat:cracker_2 | tom_scored_skin / cracker_2 (thighL) | depth 5 mm | 1 | 152 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 1 | 264 |  |
| held_vs_surface | high | obj:egg_bowl | obj:wok | egg_bowl / prop_wok_merged_MAT_atlas_2 | depth 5 mm | 1 | 352 |  |
| poke:rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (footL) | depth 5 mm | 1 | 91.4 |  |
| needle:rat_prop | high | prop:prop_pepper | rat:plater | prop_pepper_merged_MAT_atlas_2 / plater (tail_11) | depth 5 mm | 2 | 564-568 |  |
| prop_prop | high | obj:carton | obj:tomato_1 | carton / tom_halved_0_2 | depth 5 mm | 1 | 320 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_1 | bowl_2 / peeler_1 (thighL) | depth 5 mm | 1 | 628 |  |
| prop_prop | high | obj:plating_spider | prop:prop_dish_rack | dyn_spider_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 1 | 64 |  |
| rat_prop | high | obj:spider | rat:porter_a | dyn_spider_merged_MAT_atlas_2 / porter_a (hips) | depth 5 mm | 2 | 12,28 |  |
| held_vs_holder | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 5 mm | 2 | 364,456 |  |
| rat_prop | high | obj:bowl_2 | rat:seasoner | bowl_2 / seasoner (spine_01) | depth 5 mm | 1 | 656 |  |
| held_vs_holder | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (thighL) | depth 5 mm | 1 | 68 |  |
| held_vs_surface | high | obj:noodles | prop:stand_noodle_cook | noodles / stand_noodle_cook_body | depth 5 mm | 1 | 332 |  |
| rat_prop | high | obj:spider | rat:seasoner | dyn_spider_merged_MAT_atlas_2 / seasoner (forearmL) | depth 5 mm | 1 | 204 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:chopper | egg_bowl / chopper (upper_armL) | depth 5 mm | 1 | 394 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (thighL) | depth 5 mm | 1 | 560 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (forearmR) | depth 5 mm | 1 | 464 |  |
| poke:rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (shinR) | depth 5 mm | 1 | 73.4 |  |
| poke:held_vs_surface | high | obj:carton | prop:prop_pepper | carton / prop_pepper_merged_MAT_atlas_2 | depth 5 mm | 1 | 27.4 |  |
| poke:rat_prop | high | obj:spider | rat:porter_a | dyn_spider_merged_MAT_atlas_2 / porter_a (hips) | depth 5 mm | 1 | 28 |  |
| poke:held_vs_surface | high | obj:pot | prop:prop_mug | prop_pot_merged_MAT_atlas_2 / prop_mug_merged_MAT_atlas_2 | depth 5 mm | 1 | 81.4 |  |
| poke:rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (toeR) | depth 5 mm | 1 | 84.4 |  |
| poke:rat_rat | high | rat:blancher | rat:cracker_2 | blancher / cracker_2 (thighL/thighR) | depth 5 mm | 1 | 87.5 |  |
| poke:rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (tail_05) | depth 5 mm | 1 | 92 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (tail_10) | depth 5 mm | 1 | 428 |  |
| held_vs_surface | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 1 | 412 |  |
| poke:rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 5 mm | 1 | 73.4 |  |
| rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (spine_02) | depth 4 mm | 1 | 460 |  |
| prop_prop | high | obj:plating_spider | obj:tomato_2 | dyn_spider_merged_MAT_atlas_2 / tom_blanched_skin | depth 4 mm | 1 | 188 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (thighL) | depth 4 mm | 1 | 260 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 4 mm | 1 | 380 |  |
| rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (ear_01R) | depth 4 mm | 1 | 400 |  |
| held_vs_holder | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (forearmL) | depth 4 mm | 1 | 380 |  |
| held_vs_surface | high | obj:pot | prop:prop_fruit_bowl | prop_pot_merged_MAT_atlas_2 / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 4 mm | 1 | 400 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:porter_b | prop_scallion_dishes_merged_MAT_atlas_2 / porter_b (finger_4_02R) | depth 4 mm | 1 | 672 |  |
| poke:rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (toeL) | depth 4 mm | 1 | 87.5 |  |
| poke:no_support | high | rat:noodle_cook |  |  |  | 10 | 89.4-95.5 |  |
| no_support | high | rat:noodle_cook |  |  |  | 3 | 92-100 |  |
| no_support | high | rat:blancher |  |  |  | 1 | 72 |  |
| rat_stacked | high | rat:peeler_1 | rat:porter_b |  | dist 0.0191 m | 1 | 624 |  |
| poke:no_support | high | rat:blancher |  |  |  | 1 | 73.4 |  |
| poke:rat_stacked | high | rat:scallion_wash | rat:porter_b |  | dist 0.0352 m | 1 | 92.4 |  |
| poke:rat_prop | verify | kitchen | rat:noodle_cook | kitchen_wall / noodle_cook (thighL) | depth 18 mm | 6 | 83.5-87.5 |  |
| poke:prop_prop | verify | kitchen | obj:plating_spider | kitchen_wall / spider_basket | depth 16 mm | 9 | 89.4-95.5 |  |
| rat_overlap | high | rat:taster | rat:blancher |  | dist 0.0202 m | 1 | 28 |  |
| rat_overlap | high | rat:cracker_1 | rat:porter_a |  | dist 0.03 m | 1 | 380 |  |
| poke:rat_overlap | high | rat:taster | rat:blancher |  | dist 0.0202 m | 1 | 28 |  |
| poke:audit_stale_skin | high | rat:noodle_cook |  |  | dist 0.0285 m | 10 | 89.4-95.5 |  |
| audit_stale_skin | high | rat:noodle_cook |  |  | dist 0.0278 m | 3 | 92-100 |  |
| audit_stale_skin | high | rat:blancher |  |  | dist 0.0227 m | 1 | 72 |  |
| poke:audit_stale_skin | high | rat:blancher |  |  | dist 0.0219 m | 1 | 73.4 |  |

## Allowlisted
- prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (89)
- prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (86)
- prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (115)
- prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (122)
- prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (86)
- needle:prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (48)
- prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (89)
- prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (89)
- rat_prop obj:bowl_1 / rat:noodle_cook: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (86)
- prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (86)
- needle:prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (32)
- prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (86)
- prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (86)
- needle:prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (86)
- needle:prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (32)
- needle:prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (32)
- needle:prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (86)
- prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (128)
- prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (122)
- prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (115)
- needle:prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (48)
- needle:prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (48)
- prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (86)
- needle:prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- held_vs_holder obj:bowl_1 / rat:scallion_wash: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (3)
- held_vs_surface obj:colander / obj:plating_spider: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- held_vs_holder obj:dish_greens / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:held_vs_surface obj:plating_spider / obj:pot: §gate (b): authored hand/tool contact only: tool tip in its vessel (15)
- needle:prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (86)
- prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (115)
- rat_prop obj:oil_dish / rat:blancher: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (108)
- prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (86)
- needle:prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:held_vs_surface obj:dish_whites / obj:scallions: §gate (b): authored hand/tool contact only: food in its vessel (2)
- held_vs_holder obj:bowl_1 / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- held_vs_holder obj:dish_whites / rat:taster: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:oil_dish / rat:chef: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:held_vs_holder obj:carton / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:held_vs_surface obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (3)
- held_vs_surface obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (16)
- rat_prop obj:egg_4 / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:egg_3 / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:bowl_3 / obj:chopsticks: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- held_vs_surface obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- prop_prop obj:pot / obj:tomato_2: §gate (b): authored hand/tool contact only: food in its vessel (1)
- needle:prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (16)
- poke:prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (4)
- poke:prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (9)
- held_vs_holder obj:bowl_3 / rat:porter_b: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:prop_prop obj:bowl_1 / obj:plating_spider: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- prop_prop obj:noodles / obj:pot: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_surface obj:noodles / obj:wok: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_surface obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- prop_prop obj:egg_1 / obj:ice_bath: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_holder obj:egg_1 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:held_vs_holder obj:egg_2 / rat:cracker_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (3)
- held_vs_holder obj:spider / rat:blancher: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (3)
- prop_prop obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- rat_prop obj:egg_bowl / rat:taster: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- prop_prop obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- held_vs_surface obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_surface obj:oil_dish / obj:spider: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- needle:rat_prop obj:spider / rat:plater: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:rat_prop obj:plating_spider / rat:seasoner: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:pot / rat:noodle_cook: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop kitchen / obj:egg_1: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (22)
- prop_prop kitchen / obj:egg_2: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (22)
- prop_prop kitchen / obj:egg_3: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (22)
- prop_prop kitchen / obj:egg_4: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (22)
