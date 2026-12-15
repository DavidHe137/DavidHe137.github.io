# QA audit: dir_f96a21f_s4

- commit: `f96a21f HEAD`, quality=low, every 4 s over 0-700 s, cams default,counter; runtime 369 s
- **FAIL**: 466 open issue groups (rat_prop 165, rat_float 10, needle:rat_prop 23, needle:prop_prop 5, needle:held_vs_surface 5, obj_float 3, poke:rat_prop 54, poke:held_vs_surface 11, rat_sunk 10, held_vs_surface 25, poke:rat_sunk 6, rat_rat 34, needle:rat_rat 1, poke:obj_float 1, held_vs_holder 45, prop_prop 24, needle:held_vs_holder 3, poke:rat_rat 10, poke:held_vs_holder 7, poke:prop_prop 8, needle:obj_float 1, poke:rat_float 2, poke:no_support 2, no_support 2, rat_stacked 2, rat_overlap 3, poke:audit_stale_skin 2, audit_stale_skin 2); 83 allowlisted
- **DONE gate: NOT MET**: 176 episode failures {"visible >= 10 mm":145,"float/sunk >= 10 mm":15,"prop inside furniture":16}, render 0, page errors 0, director warnings 0, pokes not reacting 0 (full list: [gate_failures.md](gate_failures.md))
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=140,350,560, 82 samples through the break (issues tagged scenario); pokes cracker_2x1@76 platerx1@73 scallion_washx1@78 porter_bx1@27 porter_ax1@81 scorerx1@84 cracker_1x4@89
- contact sheets: [default 0-672](sheet_default_01.jpg) · [counter 0-672](sheet_counter_01.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 354 (plus 201 hidden ones ≥ 1 cm, 719 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | rat_prop | obj:bowl_2 | rat:chopper | 572-636 | 68 / 68 | 34 mm | default,wide | bowl_2 / chopper (thighL) | [crop](episodes/01_rat_prop_obj-bowl_2_rat-chopper_t580.jpg) |
| 2 | needle:held_vs_surface | kitchen | obj:spider | 144-200 | 60 / 60 | 32 mm | default | kitchen_cabinets / spider_basket | [crop](episodes/02_needle-held_vs_surface_kitchen_obj-spider_t200.jpg) |
| 3 | obj_float | obj:plate_egg |  | 440-696 | 260 / 260 | 12 mm | default |  | [crop](episodes/03_obj_float_obj-plate_egg__t696.jpg) |
| 4 | obj_float | obj:scallions |  | 48-60 | 16 / 16 | 46 mm | wide |  | [crop](episodes/04_obj_float_obj-scallions__t60.jpg) |
| 5 | rat_float | rat:noodle_cook | kitchen | 292-332 | 44 / 44 | 27 mm | default |  / kitchen_cabinets | [crop](episodes/05_rat_float_rat-noodle_cook_kitchen_t332.jpg) |
| 6 | needle:rat_rat | rat:chef | rat:taster | 350-410 | 56 / 64 | 22 mm | default,wide | chef / taster (finger_4_02L/spine_02) | [crop](episodes/06_needle-rat_rat_rat-chef_rat-taster_t358.jpg) |
| 7 | rat_float | rat:noodle_cook | kitchen | 568-568 | 4 / 4 | 81 mm | default |  / kitchen_cabinets | [crop](episodes/07_rat_float_rat-noodle_cook_kitchen_t568.jpg) |
| 8 | needle:rat_prop | obj:egg_bowl | rat:taster | 350-410 | 48 / 64 | 22 mm | default | egg_bowl / taster (hips) | [crop](episodes/08_needle-rat_prop_obj-egg_bowl_rat-taster_t394.jpg) |
| 9 | needle:held_vs_holder | obj:egg_bowl | rat:chef | 350-410 | 60 / 64 | 20 mm | default | egg_bowl / chef (spine_02) | [crop](episodes/09_needle-held_vs_holder_obj-egg_bowl_rat-chef_t366.jpg) |
| 10 | poke:rat_sunk | rat:blancher | obj:ice_bath | 92.4-92.4 | 4 / 4 | 56 mm | wide |  / prop_ice_bath_merged_MAT_atlas_2 | [crop](episodes/10_poke-rat_sunk_rat-blancher_obj-ice_bath_t92.4.jpg) |
| 11 | rat_prop | kitchen | rat:blancher | 684-696 | 12 / 16 | 32 mm | default,counter,wide | kitchen_cabinets / blancher (ear_01L) | [crop](episodes/11_rat_prop_kitchen_rat-blancher_t692.jpg) |
| 12 | rat_prop | obj:bowl_1 | rat:scallion_cut | 572-592 | 24 / 24 | 21 mm | default,wide | bowl_1 / scallion_cut (thighR) | [crop](episodes/12_rat_prop_obj-bowl_1_rat-scallion_cut_t592.jpg) |
| 13 | rat_float | rat:scallion_wash | kitchen | 600-600 | 4 / 4 | 52 mm | wide |  / kitchen_cabinets | [crop](episodes/13_rat_float_rat-scallion_wash_kitchen_t600.jpg) |
| 14 | rat_sunk | rat:seasoner | prop:props_glass_merged | 516-516 | 4 / 4 | 51 mm | default |  / props_glass_merged | [crop](episodes/14_rat_sunk_rat-seasoner_prop-props_glass_merged_t516.jpg) |
| 15 | rat_sunk | rat:chopper | obj:tomato_3 | 304-304 | 4 / 4 | 50 mm | wide |  / tom_peeled_flesh | [crop](episodes/15_rat_sunk_rat-chopper_obj-tomato_3_t304.jpg) |
| 16 | rat_rat | rat:cracker_1 | rat:taster | 352-368 | 12 / 20 | 29 mm | default,wide | cracker_1 / taster (hips/ear_01R) | [crop](episodes/16_rat_rat_rat-cracker_1_rat-taster_t352.jpg) |
| 17 | needle:obj_float | obj:plate_egg |  | 560-620 | 64 / 64 | 12 mm | default |  | [crop](episodes/17_needle-obj_float_obj-plate_egg__t620.jpg) |
| 18 | poke:rat_sunk | rat:noodle_cook | obj:tomato_3 | 81.5-81.5 | 4 / 4 | 44 mm | counter |  / tom_scored_skin | [crop](episodes/18_poke-rat_sunk_rat-noodle_cook_obj-tomato_3_t81.5.jpg) |
| 19 | rat_prop | obj:spider | rat:plater | 560-568 | 12 / 12 | 25 mm | default | spider_basket / plater (toeL) | [crop](episodes/19_rat_prop_obj-spider_rat-plater_t568.jpg) |
| 20 | rat_sunk | rat:scallion_wash | obj:towel | 568-568 | 4 / 4 | 40 mm | wide |  | [crop](episodes/20_rat_sunk_rat-scallion_wash_obj-towel_t568.jpg) |
| 21 | rat_rat | rat:porter_a | rat:seasoner | 296-308 | 12 / 16 | 23 mm | default,counter,wide | porter_a / seasoner (thighL/thighL) | [crop](episodes/21_rat_rat_rat-porter_a_rat-seasoner_t308.jpg) |
| 22 | rat_rat | rat:blancher | rat:noodle_cook | 4-8 | 8 / 8 | 27 mm | default,wide | blancher / noodle_cook (thighL/hips) | [crop](episodes/22_rat_rat_rat-blancher_rat-noodle_cook_t8.jpg) |
| 23 | rat_float | rat:porter_a | kitchen | 296-304 | 8 / 12 | 26 mm | default,counter,wide |  / kitchen_counter | [crop](episodes/23_rat_float_rat-porter_a_kitchen_t304.jpg) |
| 24 | rat_prop | obj:bowl_3 | rat:plater | 440-440 | 4 / 4 | 36 mm | default,counter,wide | bowl_3 / plater (thighL) | [crop](episodes/24_rat_prop_obj-bowl_3_rat-plater_t440.jpg) |
| 25 | rat_prop | kitchen | rat:porter_b | 28-48 | 16 / 24 | 16 mm | default,wide | kitchen_cabinets / porter_b (tail_03) | [crop](episodes/25_rat_prop_kitchen_rat-porter_b_t32.jpg) |
| 26 | rat_sunk | rat:cracker_1 | obj:towel | 40-40 | 4 / 4 | 33 mm | wide |  | [crop](episodes/26_rat_sunk_rat-cracker_1_obj-towel_t40.jpg) |
| 27 | poke:rat_prop | obj:wok_spoon | rat:blancher | 84.4-85 | 8 / 4.6 | 23 mm | default,counter,wide | spoon / blancher (hips) | [crop](episodes/27_poke-rat_prop_obj-wok_spoon_rat-blancher_t85.jpg) |
| 28 | rat_prop | obj:bowl_1 | rat:porter_a | 388-388 | 4 / 4 | 32 mm | counter,wide | bowl_1 / porter_a (thighR) | [crop](episodes/28_rat_prop_obj-bowl_1_rat-porter_a_t388.jpg) |
| 29 | rat_prop | obj:wok_spoon | rat:peeler_2 | 268-276 | 12 / 12 | 18 mm | default,counter,wide | spoon / peeler_2 (spine_01) | [crop](episodes/29_rat_prop_obj-wok_spoon_rat-peeler_2_t272.jpg) |
| 30 | held_vs_holder | obj:spider | rat:blancher | 112-260 | 100 / 152 | 6 mm | default,wide,counter | dyn_spider_merged_MAT_atlas_2 / blancher (head) |  |
| 31 | poke:no_support | rat:blancher |  | 73.4-74 | 8 / 4.6 | 20 mm | wide |  | [crop](episodes/30_poke-no_support_rat-blancher__t74.jpg) |
| 32 | rat_prop | obj:spider | rat:plater | 500-504 | 8 / 8 | 20 mm | default | spider_basket / plater (footL) | [crop](episodes/31_rat_prop_obj-spider_rat-plater_t504.jpg) |
| 33 | rat_rat | rat:seasoner | rat:taster | 172-172 | 4 / 4 | 27 mm | default,wide | seasoner / taster (hips/upper_armL) | [crop](episodes/32_rat_rat_rat-seasoner_rat-taster_t172.jpg) |
| 34 | poke:held_vs_surface | kitchen | obj:scallions | 27.4-30.5 | 16 / 7.1 | 13 mm | default | kitchen_counter / scal_whole_leaves | [crop](episodes/33_poke-held_vs_surface_kitchen_obj-scallions_t30.5.jpg) |
| 35 | rat_sunk | rat:scallion_wash | obj:towel | 92-92 | 4 / 4 | 27 mm | wide |  | [crop](episodes/34_rat_sunk_rat-scallion_wash_obj-towel_t92.jpg) |
| 36 | poke:rat_sunk | rat:scallion_wash | obj:towel | 92-92 | 4 / 4 | 27 mm | wide |  | [crop](episodes/35_poke-rat_sunk_rat-scallion_wash_obj-towel_t92.jpg) |
| 37 | rat_float | rat:porter_b | kitchen | 376-376 | 4 / 4 | 26 mm | default |  / kitchen_cabinets | [crop](episodes/36_rat_float_rat-porter_b_kitchen_t376.jpg) |
| 38 | poke:prop_prop | kitchen | obj:plating_spider | 91-95.5 | 12 / 8.5 | 15 mm | default,wide | kitchen_wall / spider_basket | [crop](episodes/37_poke-prop_prop_kitchen_obj-plating_spider_t93.jpg) |
| 39 | rat_prop | obj:bowl_3 | rat:scallion_wash | 628-628 | 4 / 4 | 26 mm | default | bowl_3 / scallion_wash (hips) | [crop](episodes/38_rat_prop_obj-bowl_3_rat-scallion_wash_t628.jpg) |
| 40 | rat_prop | obj:oil_dish | rat:chef | 428-432 | 4 / 8 | 26 mm | default | oil_dish / chef (shinR) | [crop](episodes/39_rat_prop_obj-oil_dish_rat-chef_t428.jpg) |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 27 mm | 63 | 0-4,16,96-332 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 25 mm | 66 | 0-48,56-72,84-96,108-124,136-160,452,460… |  |
| rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (head) | depth 33 mm | 26 | 12,28,292-296,304,336-340,348,356,364-37… |  |
| rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (thighL) | depth 34 mm | 18 | 572-636,652 |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | gap 81 mm | 14 | 8,104,292-332,568 |  |
| needle:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (spine_01) | depth 31 mm | 20 | 140-200,560,588,600,616 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 25 mm | 37 | 40-44,52,60-64,72,80,88-92,100,112,120-1… |  |
| needle:prop_prop | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 15 | 144-200 |  |
| needle:held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 32 mm | 15 | 144-200 |  |
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (ear_01L) | depth 32 mm | 14 | 8,20,32-36,104,140,176,196,212,576,596,6… |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 10 | 0-20,48-60 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (spine_01) | depth 27 mm | 25 | 27.4-30.5,73.4,80.5-95.5 |  |
| poke:held_vs_surface | high | obj:bowl_1 | obj:pot | bowl_1 / prop_pot_merged_MAT_atlas_2 | depth 34 mm | 4 | 87.5-90.4 |  |
| poke:held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets / prop_pot_merged_MAT_atlas_2 | depth 32 mm | 9 | 87.5-95.5 |  |
| rat_prop | high | kitchen | rat:plater | kitchen_cabinets / plater (tail_01) | depth 25 mm | 29 | 0,16,48,60,68,76,100,112,144,192,208,220… |  |
| rat_sunk | high | rat:scallion_wash | obj:towel |  | depth 40 mm | 2 | 92,568 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (shinR) | depth 37 mm | 2 | 516-520 |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (thighR) | depth 38 mm | 2 | 600,632 |  |
| rat_prop | high | prop:stand_blancher | rat:porter_b | stand_blancher_body / porter_b (head) | depth 34 mm | 1 | 12 |  |
| held_vs_surface | high | obj:bowl_1 | obj:pot | bowl_1 / prop_pot_merged_MAT_atlas_2 | depth 48 mm | 1 | 88 |  |
| held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 40 mm | 1 | 88 |  |
| rat_sunk | high | rat:chopper | obj:tomato_3 |  / tom_peeled_flesh | depth 50 mm | 1 | 304 |  |
| rat_sunk | high | rat:scorer | obj:tomato_3 |  / tom_quartered_2_1 | depth 38 mm | 1 | 312 |  |
| rat_float | high | rat:porter_b | obj:compost |  / compost_contents | gap 35 mm | 1 | 396 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (thighL) | depth 36 mm | 1 | 440 |  |
| rat_sunk | high | rat:seasoner | prop:props_glass_merged |  / props_glass_merged | depth 51 mm | 1 | 516 |  |
| rat_float | high | rat:scallion_wash | kitchen |  / kitchen_cabinets | gap 52 mm | 1 | 600 |  |
| rat_sunk | high | rat:porter_a | kitchen |  / kitchen_counter | depth 35 mm | 1 | 600 |  |
| held_vs_surface | high | obj:bowl_1 | obj:bowl_3 | bowl_1 / bowl_3 | depth 50 mm | 1 | 628 |  |
| rat_sunk | high | rat:blancher | prop:props_glass_merged |  / props_glass_merged | depth 49 mm | 1 | 688 |  |
| poke:rat_sunk | high | rat:noodle_cook | obj:tomato_3 |  / tom_scored_skin | depth 44 mm | 1 | 81.5 |  |
| poke:rat_sunk | high | rat:blancher | obj:ice_bath |  / prop_ice_bath_merged_MAT_atlas_2 | depth 56 mm | 1 | 92.4 |  |
| poke:rat_sunk | high | rat:blancher | prop:props_glass_merged |  / props_glass_merged | depth 50 mm | 1 | 93 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (head) | depth 33 mm | 2 | 27.4-28 |  |
| rat_sunk | high | rat:cracker_1 | obj:towel |  | depth 33 mm | 1 | 40 |  |
| rat_prop | high | obj:spider | rat:plater | spider_basket / plater (toeL) | depth 25 mm | 25 | 4-8,16-32,40-44,52-56,64-76,84,92,100,10… |  |
| rat_prop | high | obj:bowl_1 | rat:seasoner | bowl_1 / seasoner (spine_02) | depth 32 mm | 1 | 632 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (thighR) | depth 32 mm | 1 | 388 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (shinR) | depth 31 mm | 2 | 328,392 |  |
| held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets / prop_pot_merged_MAT_atlas_2 | depth 31 mm | 3 | 92-100 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (hips/ear_01R) | depth 29 mm | 6 | 88,352,360,368,448,456 |  |
| poke:rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (head) | depth 24 mm | 15 | 27.4-28,74-76.5,81.4-90.4,94.5-95.5 |  |
| needle:held_vs_surface | high | obj:plating_spider | prop:stand_noodle_cook | dyn_spider_merged_MAT_atlas_2 / stand_noodle_cook_body | depth 24 mm | 15 | 354-410 |  |
| obj_float | high | obj:plate_egg |  |  | gap 12 mm | 65 | 440-696 |  |
| rat_rat | high | rat:seasoner | rat:taster | seasoner / taster (hips/upper_armL) | depth 27 mm | 3 | 172,436-440 |  |
| needle:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 23 mm | 16 | 140-200 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (thighL/hips) | depth 27 mm | 2 | 4-8 |  |
| poke:held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 26 mm | 4 | 87.5-90.4 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (hips) | depth 22 mm | 16 | 350-410 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:noodle_cook | tom_scored_skin / noodle_cook (hips) | depth 27 mm | 2 | 81.4-81.5 |  |
| rat_float | high | rat:porter_a | kitchen |  / kitchen_counter | gap 26 mm | 3 | 296,304,388 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:noodle_cook | tom_scored_skin / noodle_cook (hips) | depth 26 mm | 4 | 81.4-83.5 |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_counter / noodle_cook (tail_14) | depth 10 mm | 51 | 4-8,88,104,120-132,140-164,172-180,188-2… |  |
| poke:rat_sunk | high | rat:scallion_wash | obj:towel |  | depth 27 mm | 1 | 92 |  |
| needle:rat_rat | high | rat:chef | rat:taster | chef / taster (finger_4_02L/spine_02) | depth 22 mm | 15 | 350-378,386-410 |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (spine_01) | depth 24 mm | 7 | 352,372-376,408-416,424 |  |
| poke:obj_float | high | obj:spider |  |  | gap 15 mm | 34 | 27.4-30.5,73.4-95.5 |  |
| poke:rat_prop | high | obj:spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 19 mm | 23 | 28-30.5,73.4-85,89.4-92 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (forearmL) | depth 24 mm | 6 | 356-360,368,380,428-432 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (forearmR) | depth 26 mm | 2 | 428-432 |  |
| rat_float | high | rat:porter_b | kitchen |  / kitchen_cabinets | gap 26 mm | 1 | 376 |  |
| rat_prop | high | obj:oil_dish | rat:scallion_cut | oil_dish / scallion_cut (shinR) | depth 25 mm | 2 | 400-404 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (head) | depth 24 mm | 7 | 492,572-592 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_wash | bowl_3 / scallion_wash (hips) | depth 26 mm | 1 | 628 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (hips) | depth 21 mm | 15 | 248,336,448,464,476,484,492,500,508,516,… |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 25 mm | 3 | 492,504,516 |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (tail_01) | depth 23 mm | 7 | 360-368,424,436-440,452 |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (tail_03) | depth 16 mm | 27 | 28-32,40,48,60,80,88,96,108,120,128,156,… |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (ear_01L) | depth 25 mm | 2 | 392-396 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 85 | 360-696 |  |
| held_vs_surface | high | obj:plating_spider | obj:spider | dyn_spider_merged_MAT_atlas_2 / spider_basket | depth 25 mm | 2 | 148,228 |  |
| rat_prop | high | obj:bowl_2 | rat:blancher | bowl_2 / blancher (ear_01R) | depth 24 mm | 2 | 596,656 |  |
| needle:rat_prop | high | kitchen | rat:plater | kitchen_cabinets / plater (hips) | depth 19 mm | 17 | 410,560-620 |  |
| needle:held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_02) | depth 20 mm | 16 | 350-410 |  |
| obj_float | high | obj:spider |  |  | gap 15 mm | 28 | 0-108 |  |
| rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (ear_01R/hips) | depth 24 mm | 2 | 96,148 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (hips) | depth 24 mm | 3 | 372,380,436 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 216 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 24 mm | 2 | 0-4 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 1 | 8 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 1 | 8 |  |
| rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (head/hips) | depth 24 mm | 1 | 32 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 1 | 196 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 8 | 0-4,320-340 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 175 | 0-696 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (ear_01R) | depth 24 mm | 2 | 428,544 |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 23 mm | 2 | 94.5-95.5 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (hips) | depth 23 mm | 3 | 360-368 |  |
| poke:rat_prop | high | obj:wok_spoon | rat:blancher | spoon / blancher (hips) | depth 23 mm | 2 | 84.4-85 |  |
| rat_rat | high | rat:porter_a | rat:seasoner | porter_a / seasoner (thighL/thighL) | depth 23 mm | 3 | 296,304-308 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 48 | 140-200,350-410,560-620 |  |
| held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_whole_skin / scorer (ear_01R) | depth 23 mm | 2 | 16-20 |  |
| poke:rat_rat | high | rat:noodle_cook | rat:seasoner | noodle_cook / seasoner (tail_03/hips) | depth 23 mm | 1 | 86.5 |  |
| held_vs_surface | high | kitchen | obj:bowl_1 | kitchen_counter / bowl_1 | depth 23 mm | 1 | 600 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (toeR) | depth 23 mm | 2 | 508,692 |  |
| rat_prop | high | obj:tomato_3 | rat:chopper | tom_peeled_flesh / chopper (ear_01R) | depth 22 mm | 2 | 300-304 |  |
| rat_prop | high | obj:towel | rat:cracker_1 | towel / cracker_1 (forearmL) | depth 19 mm | 12 | 0-16,32,40,252,260,320,328,676 |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 87 | 352-696 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (thighR) | depth 22 mm | 2 | 592,616 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (ear_01R) | depth 23 mm | 1 | 280 |  |
| poke:rat_sunk | high | rat:blancher | obj:wok_spoon |  / spoon | depth 23 mm | 1 | 84.5 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 22 mm | 2 | 236-240 |  |
| poke:held_vs_holder | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_01) | depth 20 mm | 7 | 75.5-77,89.4-90.4 |  |
| held_vs_surface | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 22 mm | 1 | 300 |  |
| needle:rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (tail_05) | depth 22 mm | 1 | 350 |  |
| poke:held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 6 | 74-77,90.4 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 21 mm | 4 | 0-12 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_01) | depth 21 mm | 2 | 352-356 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (hips) | depth 21 mm | 2 | 94.5-95.5 |  |
| needle:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_10) | depth 20 mm | 7 | 140,156,164-172,188-192 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (tail_13) | depth 12 mm | 31 | 116,124-132,140-144,152-156,164-184,192,… |  |
| poke:rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 22 mm | 1 | 95.5 |  |
| held_vs_holder | high | obj:colander | rat:plater | prop_colander_merged_MAT_atlas_2 / plater (spine_02) | depth 21 mm | 3 | 436,480-484 |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 87 | 0-64,420-696 |  |
| needle:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (head) | depth 11 mm | 32 | 144-160,172-176,188-192,200,354-358,366-… |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 2 | 128,144 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 20 mm | 2 | 132,140 |  |
| poke:rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 20 mm | 3 | 78.5,86.5,92.4 |  |
| poke:rat_prop | high | obj:pot | rat:peeler_2 | prop_pot_merged_MAT_atlas_2 / peeler_2 (spine_01) | depth 20 mm | 3 | 77-79.5 |  |
| needle:rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 20 mm | 1 | 140 |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 1 | 48 |  |
| held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 1 | 76 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (tail_05/hips) | depth 19 mm | 4 | 320,600,612,620 |  |
| rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (ear_01R/hips) | depth 20 mm | 2 | 596,624 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (thighR) | depth 18 mm | 7 | 188-192,228-232,268-276 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_a_merged_MAT_atlas_2 / porter_b (ear_01L) | depth 20 mm | 2 | 40,64 |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 19 mm | 4 | 28-32,40-44 |  |
| poke:rat_prop | high | obj:pot | rat:peeler_1 | prop_pot_merged_MAT_atlas_2 / peeler_1 (spine_02) | depth 19 mm | 4 | 74-77 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (thighR) | depth 14 mm | 16 | 350-410 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (shinR/hips) | depth 19 mm | 1 | 40 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_quartered_3_1 / chopper (hips) | depth 17 mm | 7 | 40,52,92-96,124,140,336 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (upper_armR) | depth 18 mm | 4 | 24,32-40 |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (spine_01/hips) | depth 17 mm | 7 | 4-16,32,368,688 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 27.4-30.5,73.4-95.5 |  |
| poke:rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (ear_01L) | depth 18 mm | 3 | 27.4-30.5 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 4 | 24,32-40 |  |
| held_vs_holder | high | obj:plate_egg | rat:taster | plate_egg / taster (spine_02) | depth 19 mm | 1 | 432 |  |
| poke:rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (ear_01L/hips) | depth 19 mm | 1 | 27.4 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (shinR) | depth 15 mm | 12 | 344,376,388-392,400-424,432 |  |
| poke:rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (ear_01R) | depth 18 mm | 3 | 27.4-30.5 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 2 | 0-4 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (tail_01) | depth 18 mm | 1 | 68 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 15 mm | 12 | 73.4,78.4-80.5,86.5-87.5,92-94.5 |  |
| prop_prop | high | kitchen | obj:noodle_clump_3 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 18 mm | 1 | 464 |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_counter | gap 18 mm | 1 | 64 |  |
| rat_float | high | rat:chopper | kitchen |  / kitchen_counter | gap 18 mm | 1 | 656 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (upper_armL) | depth 18 mm | 2 | 304,312 |  |
| poke:held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 2 | 29.5-30.5 |  |
| held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 18 mm | 1 | 88 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (ear_01L) | depth 17 mm | 4 | 24,32-40 |  |
| poke:rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (toeR) | depth 17 mm | 2 | 27.4-28 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (hips) | depth 18 mm | 1 | 316 |  |
| rat_rat | high | rat:blancher | rat:peeler_1 | blancher / peeler_1 (thighL/spine_01) | depth 18 mm | 1 | 592 |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (neck) | depth 11 mm | 22 | 4,20,44,84,92-96,112,124,144,208,316,380… |  |
| held_vs_holder | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01R) | depth 18 mm | 1 | 156 |  |
| poke:rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (spine_02) | depth 18 mm | 1 | 86.5 |  |
| rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (toeR) | depth 17 mm | 2 | 28-32 |  |
| rat_sunk | high | rat:seasoner | obj:oil_dish |  | depth 17 mm | 1 | 436 |  |
| poke:rat_prop | high | obj:egg_2 | rat:porter_b | egg_whole / porter_b (toeR) | depth 17 mm | 2 | 27.4-28 |  |
| rat_prop | high | obj:salt | rat:seasoner | prop_salt_merged_FOOD_atlas_6 / seasoner (shoulderR) | depth 17 mm | 1 | 176 |  |
| needle:obj_float | high | obj:plate_egg |  |  | gap 12 mm | 16 | 560-620 |  |
| rat_sunk | high | rat:porter_b | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 17 mm | 1 | 64 |  |
| rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (spine_01) | depth 17 mm | 1 | 400 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (thighR) | depth 17 mm | 2 | 16-20 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (spine_01/head) | depth 16 mm | 4 | 36,292,304,332 |  |
| rat_prop | high | obj:oil_dish | rat:seasoner | oil_dish / seasoner (thighR) | depth 17 mm | 1 | 436 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 33 | 112-124,132-144,152-188,196-208,216-228,… |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (forearmL) | depth 17 mm | 1 | 256 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (tail_07/shoulderL) | depth 16 mm | 3 | 8,332,372 |  |
| rat_prop | high | obj:towel | rat:scallion_wash | towel / scallion_wash (spine_01) | depth 16 mm | 2 | 92,568 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_FOOD_atlas_6 / seasoner (head) | depth 16 mm | 2 | 172,184 |  |
| rat_prop | high | obj:egg_2 | rat:porter_b | egg_whole / porter_b (toeR) | depth 17 mm | 1 | 28 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (ear_01L/hips) | depth 16 mm | 2 | 12,28 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 12 mm | 16 | 140-200 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (shoulderR/thighR) | depth 16 mm | 2 | 428-432 |  |
| needle:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 32 | 350-410,560-620 |  |
| poke:rat_prop | high | obj:brush | rat:scorer | brush / scorer (thighR) | depth 17 mm | 1 | 29.5 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (spine_01) | depth 16 mm | 1 | 620 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (thighR) | depth 16 mm | 1 | 96 |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 15 mm | 4 | 352,432,444,508 |  |
| rat_prop | high | prop:stand_blancher | rat:plater | stand_blancher_body / plater (thighR) | depth 16 mm | 2 | 0,564 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (ear_01R) | depth 16 mm | 1 | 612 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (spine_02) | depth 15 mm | 2 | 100-104 |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (thighL) | depth 15 mm | 4 | 48,92,596,684 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (spine_02) | depth 16 mm | 1 | 340 |  |
| needle:held_vs_surface | high | kitchen | obj:plating_spider | kitchen_cabinets / spider_basket | depth 11 mm | 15 | 354-410 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_scored_skin / chopper (upper_armL) | depth 15 mm | 3 | 40,52,336 |  |
| rat_rat | high | rat:blancher | rat:taster | blancher / taster (hips/tail_03) | depth 15 mm | 1 | 164 |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_wash | dish_whites / scallion_wash (footR) | depth 15 mm | 1 | 91 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (footL) | depth 15 mm | 1 | 372 |  |
| poke:prop_prop | high | obj:egg_1 | prop:prop_pepper | egg_whole / prop_pepper_merged_MAT_atlas_2 | depth 15 mm | 1 | 27.4 |  |
| poke:rat_rat | high | rat:blancher | rat:cracker_2 | blancher / cracker_2 (hips/thighR) | depth 15 mm | 1 | 89.4 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (ear_01R) | depth 15 mm | 1 | 660 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 8 mm | 21 | 120-128,140-144,156-164,176-180,188,196,… |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_14) | depth 13 mm | 7 | 4-16,24,32,40 |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (neck) | depth 11 mm | 13 | 81.5-85,89.4-95.5 |  |
| poke:held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 13 mm | 4 | 27.4-30.5 |  |
| needle:rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (tail_14) | depth 11 mm | 11 | 140,160-188,196-200 |  |
| poke:held_vs_holder | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (head) | depth 12 mm | 8 | 82-89.4 |  |
| poke:rat_prop | high | obj:egg_4 | rat:porter_b | egg_whole / porter_b (forearmR) | depth 14 mm | 1 | 27.4 |  |
| poke:rat_rat | high | rat:blancher | rat:taster | blancher / taster (thighR/spine_01) | depth 14 mm | 1 | 92.4 |  |
| rat_prop | high | prop:stand_chef | rat:seasoner | stand_chef_merged_MAT_atlas_2 / seasoner (spine_02) | depth 13 mm | 3 | 436-444 |  |
| rat_rat | high | rat:blancher | rat:plater | blancher / plater (hips/head) | depth 14 mm | 1 | 0 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (forearmL) | depth 14 mm | 1 | 80 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (head) | depth 14 mm | 1 | 380 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_2 | cracker_1 / peeler_2 (spine_01/spine_02) | depth 14 mm | 1 | 336 |  |
| rat_rat | high | rat:noodle_cook | rat:plater | noodle_cook / plater (head/head) | depth 14 mm | 1 | 0 |  |
| poke:rat_prop | high | obj:pot | rat:scorer | prop_pot_merged_MAT_atlas_2 / scorer (neck) | depth 12 mm | 5 | 78.4-81.5 |  |
| needle:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (tail_01) | depth 9 mm | 16 | 140-200 |  |
| needle:prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 16 | 560-620 |  |
| rat_float | high | rat:plater | kitchen |  / kitchen_counter | gap 13 mm | 2 | 500,536 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (shinR/hips) | depth 14 mm | 1 | 44 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (chest) | depth 14 mm | 1 | 436 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (forearmR) | depth 13 mm | 4 | 596,604,620,628 |  |
| poke:rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 14 mm | 1 | 91.4 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_quartered_1_2 / tom_quartered_0_1 | depth 13 mm | 3 | 328-336 |  |
| poke:rat_prop | high | prop:prop_board | rat:noodle_cook | prop_board_merged_MAT_atlas_2 / noodle_cook (tail_01) | depth 13 mm | 2 | 78.4-78.5 |  |
| rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (head/hips) | depth 13 mm | 1 | 520 |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (tail_01) | depth 11 mm | 9 | 40,68,196,228,336,432,448,464,564 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 13 mm | 2 | 184-188 |  |
| rat_rat | high | rat:blancher | rat:seasoner | blancher / seasoner (ear_01L/spine_01) | depth 13 mm | 1 | 208 |  |
| rat_prop | high | obj:ice_bath | rat:blancher | prop_ice_bath_merged_ICE_cubes / blancher (head) | depth 13 mm | 2 | 92,688 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01R) | depth 13 mm | 3 | 128-132,160 |  |
| rat_prop | high | obj:tasting_spoon | rat:plater | tasting_spoon / plater (tail_07) | depth 13 mm | 2 | 520,536 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (forearmR) | depth 13 mm | 1 | 60 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 3 | 608-616 |  |
| poke:rat_prop | high | obj:towel | rat:scallion_wash | towel / scallion_wash (spine_02) | depth 13 mm | 2 | 75.5,92 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_counter / spider_basket | depth 11 mm | 8 | 116,136,156,176-180,220,240,256 |  |
| poke:rat_prop | high | obj:ice_bath | rat:blancher | prop_ice_bath_merged_MAT_atlas_2 / blancher (shoulderL) | depth 12 mm | 3 | 92-93 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (hips) | depth 12 mm | 3 | 108,224,236 |  |
| held_vs_surface | high | obj:bowl_3 | obj:colander | bowl_3 / prop_colander_merged_MAT_atlas_2 | depth 13 mm | 1 | 480 |  |
| rat_prop | high | obj:salt | rat:taster | prop_salt_merged_FOOD_atlas_6 / taster (thighR) | depth 13 mm | 1 | 172 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_quartered_2_1 / chopper (head) | depth 13 mm | 1 | 340 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:blancher | tasting_spoon / blancher (thighR) | depth 13 mm | 1 | 93 |  |
| needle:rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (footR) | depth 8 mm | 16 | 350-410 |  |
| rat_float | high | rat:scallion_cut | kitchen |  / kitchen_counter | gap 12 mm | 2 | 336,492 |  |
| rat_prop | high | obj:tomato_3 | rat:scorer | tom_quartered_2_1 / scorer (hips) | depth 13 mm | 1 | 312 |  |
| rat_prop | high | obj:egg_4 | rat:porter_b | egg_whole / porter_b (tail_13) | depth 12 mm | 1 | 396 |  |
| rat_prop | high | obj:colander | rat:cracker_1 | colander_body / cracker_1 (spine_02) | depth 12 mm | 1 | 480 |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_counter | depth 12 mm | 1 | 296 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (head) | depth 12 mm | 1 | 540 |  |
| poke:rat_float | high | rat:noodle_cook | kitchen |  / kitchen_counter | gap 12 mm | 1 | 78.4 |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter / peeler_1 (upper_armR) | depth 12 mm | 2 | 236,616 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (thighR) | depth 12 mm | 1 | 376 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 11 mm | 4 | 384,424,432,452 |  |
| needle:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (spine_02) | depth 7 mm | 15 | 144-200 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (shinR) | depth 11 mm | 2 | 464,480 |  |
| poke:rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (footR) | depth 11 mm | 2 | 80.5,90.4 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 6 | 36-40,68,112,144,208 |  |
| held_vs_holder | high | obj:scallions | rat:scallion_wash | scal_whole_leaves / scallion_wash (head) | depth 12 mm | 1 | 44 |  |
| poke:rat_prop | high | prop:prop_candle | rat:noodle_cook | candle_wax / noodle_cook (spine_01) | depth 11 mm | 1 | 86.5 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 1 | 304 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 9 mm | 7 | 368,460,468,504,520,528,536 |  |
| rat_prop | high | obj:recipe_card | rat:peeler_1 | recipe_card / peeler_1 (spine_01) | depth 11 mm | 1 | 632 |  |
| needle:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (tail_03) | depth 6 mm | 16 | 140-200 |  |
| needle:rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (spine_02) | depth 11 mm | 1 | 350 |  |
| held_vs_holder | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (head) | depth 11 mm | 2 | 76,104 |  |
| poke:rat_prop | high | obj:towel | rat:cracker_1 | towel / cracker_1 (forearmL) | depth 11 mm | 2 | 29.5-30.5 |  |
| prop_prop | high | kitchen | obj:egg_4 | kitchen_cabinets / egg_whole | depth 11 mm | 1 | 28 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footR) | depth 9 mm | 8 | 456,468,492,504,512-520,544 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_b | egg_bowl / porter_b (shoulderL) | depth 11 mm | 1 | 320 |  |
| rat_prop | high | obj:compost | rat:blancher | compost_bowl / blancher (shoulderL) | depth 11 mm | 1 | 128 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (spine_02) | depth 11 mm | 1 | 176 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 11 mm | 1 | 268 |  |
| poke:rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (spine_01/tail_07) | depth 11 mm | 1 | 92.4 |  |
| rat_prop | high | obj:scallions | rat:scallion_cut | scal_whole_band / scallion_cut (spine_02) | depth 11 mm | 1 | 64 |  |
| poke:prop_prop | high | kitchen | obj:egg_3 | kitchen_cabinets / egg_whole | depth 10 mm | 4 | 27.4-30.5 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (thighR) | depth 9 mm | 7 | 340,352-368,376 |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (head/head) | depth 11 mm | 1 | 620 |  |
| rat_float | high | rat:taster | prop:stand_chef |  / stand_chef_merged_MAT_atlas_2 | gap 10 mm | 1 | 428 |  |
| poke:held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 10 mm | 2 | 89.4-90 |  |
| poke:prop_prop | high | kitchen | obj:egg_4 | kitchen_cabinets / egg_whole | depth 10 mm | 1 | 28 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (finger_1_02L) | depth 10 mm | 3 | 8,16,300 |  |
| prop_prop | high | kitchen | obj:egg_3 | kitchen_cabinets / egg_whole | depth 10 mm | 1 | 28 |  |
| rat_prop | high | obj:carton | rat:chopper | carton / chopper (upper_armR) | depth 10 mm | 1 | 324 |  |
| poke:rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (toeL) | depth 10 mm | 1 | 87.5 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (ear_01R) | depth 10 mm | 2 | 90-90.4 |  |
| prop_prop | high | obj:noodles | prop:prop_dish_rack | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_dish_rack_merged_MAT_atlas_2 | depth 10 mm | 1 | 408 |  |
| rat_prop | high | prop:prop_pepper | rat:plater | prop_pepper_merged_MAT_atlas_2 / plater (thighL) | depth 10 mm | 1 | 500 |  |
| rat_prop | high | obj:recipe_card | rat:chopper | recipe_card / chopper (spine_01) | depth 10 mm | 1 | 660 |  |
| poke:rat_prop | high | obj:egg_2 | rat:cracker_1 | egg_whole / cracker_1 (tail_05) | depth 10 mm | 1 | 87.5 |  |
| rat_prop | high | obj:egg_1 | rat:porter_b | egg_whole / porter_b (tail_11) | depth 10 mm | 1 | 32 |  |
| needle:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 16 | 560-620 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (thighL) | depth 10 mm | 1 | 312 |  |
| needle:held_vs_surface | high | obj:spider | prop:prop_pepper | dyn_spider_merged_MAT_atlas_2 / prop_pepper_merged_MAT_atlas_2 | depth 5 mm | 15 | 144-200 |  |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (spine_02) | depth 10 mm | 2 | 308,336 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (upper_armR) | depth 10 mm | 2 | 324-328 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 10 mm | 1 | 112 |  |
| rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (head) | depth 9 mm | 3 | 20,28,40 |  |
| held_vs_surface | high | obj:scallions | prop:stand_porters_group | scal_whole_leaves / stand_porter_a_merged_MAT_atlas_2 | depth 9 mm | 2 | 40-44 |  |
| held_vs_holder | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (forearmR) | depth 10 mm | 1 | 336 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / spider_basket | depth 9 mm | 4 | 340,348-352,360 |  |
| rat_prop | high | obj:dish_greens | rat:seasoner | dish_greens / seasoner (hips) | depth 9 mm | 2 | 504,512 |  |
| poke:held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 9 mm | 2 | 27.4-28 |  |
| held_vs_surface | high | obj:spider | obj:tomato_2 | spider_basket / tom_blanched_stem_1 | depth 10 mm | 1 | 168 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 9 mm | 3 | 296-300,324 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_a | stand_porter_a_merged_MAT_atlas_2 / porter_a (head) | depth 9 mm | 1 | 408 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_1 | bowl_3 / peeler_1 (forearmL) | depth 9 mm | 1 | 596 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (thighR) | depth 9 mm | 1 | 608 |  |
| poke:prop_prop | high | kitchen | obj:egg_1 | kitchen_cabinets / egg_whole | depth 9 mm | 3 | 28-30.5 |  |
| prop_prop | high | kitchen | obj:egg_1 | kitchen_cabinets / egg_whole | depth 9 mm | 1 | 28 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 8 mm | 6 | 0-20 |  |
| rat_prop | high | obj:wok_eggs | rat:taster | scrambled_egg / taster (thighL) | depth 9 mm | 2 | 380,428 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 8 mm | 5 | 90.4-92.4 |  |
| held_vs_surface | high | kitchen | obj:carton | kitchen_cabinets / carton | depth 9 mm | 1 | 28 |  |
| rat_rat | high | rat:cracker_1 | rat:plater | cracker_1 / plater (hips/spine_02) | depth 9 mm | 1 | 480 |  |
| held_vs_surface | high | kitchen | obj:ladle | kitchen_cabinets / dyn_ladle_merged_MAT_atlas_2 | depth 9 mm | 1 | 532 |  |
| rat_prop | high | obj:pot | rat:peeler_1 | prop_pot_merged_MAT_atlas_2 / peeler_1 (neck) | depth 9 mm | 1 | 76 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 9 mm | 1 | 268 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (upper_armR) | depth 9 mm | 1 | 384 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 6 | 0-20 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 9 mm | 1 | 28 |  |
| rat_prop | high | obj:tomato_2 | rat:scorer | tom_quartered_2_2 / scorer (forearmL) | depth 9 mm | 1 | 316 |  |
| poke:held_vs_surface | high | kitchen | obj:carton | kitchen_cabinets / carton | depth 8 mm | 2 | 28-29.5 |  |
| poke:rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01R) | depth 8 mm | 2 | 87.5-90.4 |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (toeL) | depth 8 mm | 4 | 24,196,296,304 |  |
| rat_prop | high | obj:chopsticks | rat:porter_a | dyn_chopsticks_b / porter_a (footL) | depth 9 mm | 1 | 308 |  |
| rat_prop | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (head) | depth 7 mm | 5 | 420,448,492,504,528 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (thighR) | depth 9 mm | 1 | 276 |  |
| poke:held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 4 | 27.4-30.5 |  |
| poke:rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (upper_armL) | depth 9 mm | 1 | 28 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_10) | depth 9 mm | 1 | 36 |  |
| rat_prop | high | prop:stand_reader | rat:blancher | stand_reader_merged_MAT_atlas_2 / blancher (head) | depth 9 mm | 1 | 684 |  |
| needle:rat_prop | high | misc:posters | rat:seasoner | ? / seasoner (finger_1_02R) | depth 8 mm | 4 | 160,188-192,592 |  |
| poke:rat_prop | high | obj:pot | rat:scallion_cut | prop_pot_merged_MAT_atlas_2 / scallion_cut (hips) | depth 8 mm | 1 | 73.4 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 6 | 0-20 |  |
| poke:prop_prop | high | misc:posters | obj:plating_spider | ? / spider_basket | depth 8 mm | 2 | 91-91.4 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged_MAT_atlas_2 / porter_a (shoulderL) | depth 8 mm | 1 | 380 |  |
| rat_prop | high | obj:egg_3 | rat:porter_b | egg_whole / porter_b (tail_11) | depth 8 mm | 1 | 396 |  |
| poke:held_vs_holder | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (spine_01) | depth 8 mm | 1 | 90 |  |
| held_vs_holder | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (forearmL) | depth 7 mm | 4 | 596-604,624 |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (tail_01) | depth 7 mm | 4 | 20,36,316,324 |  |
| held_vs_holder | high | obj:ladle | rat:plater | dyn_ladle_merged_MAT_atlas_2 / plater (head) | depth 7 mm | 3 | 532-536,560 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (head/ear_01L) | depth 8 mm | 2 | 73.4-74 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 7 mm | 5 | 312,328-340 |  |
| rat_prop | high | obj:spider | rat:porter_b | dyn_spider_merged_MAT_atlas_2 / porter_b (thighR) | depth 8 mm | 1 | 12 |  |
| rat_prop | high | obj:towel | rat:blancher | towel / blancher (hips) | depth 8 mm | 1 | 16 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01R) | depth 8 mm | 1 | 88 |  |
| held_vs_surface | high | obj:carton | obj:pot | carton / prop_pot_merged_MAT_atlas_2 | depth 8 mm | 1 | 400 |  |
| rat_prop | high | prop:stand_chef | rat:noodle_cook | stand_chef_merged_MAT_atlas_2 / noodle_cook (head) | depth 8 mm | 1 | 612 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 2 | 24-28 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_25 / peeler_1 (head) | depth 8 mm | 1 | 268 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (thighR) | depth 8 mm | 1 | 448 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:cracker_2 | tom_scored_skin / cracker_2 (thighL) | depth 8 mm | 1 | 94.5 |  |
| needle:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (footR) | depth 8 mm | 1 | 140 |  |
| needle:rat_prop | high | obj:spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (ear_01L) | depth 6 mm | 7 | 560-564,588-592,600,612-616 |  |
| held_vs_surface | high | obj:carton | obj:egg_1 | carton / egg_whole | depth 8 mm | 1 | 48 |  |
| poke:held_vs_surface | high | obj:carton | prop:prop_pepper | carton / prop_pepper_merged_MAT_atlas_2 | depth 8 mm | 1 | 27.4 |  |
| rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (thighR/upper_armR) | depth 8 mm | 1 | 444 |  |
| held_vs_surface | high | obj:carton | obj:ice_bath | carton / prop_ice_bath_merged_MAT_atlas_2 | depth 7 mm | 1 | 36 |  |
| needle:held_vs_holder | high | obj:ladle | rat:plater | dyn_ladle_merged_MAT_atlas_2 / plater (head) | depth 7 mm | 1 | 560 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_scored_skin / scorer (tail_03) | depth 7 mm | 1 | 40 |  |
| rat_prop | high | obj:pot | rat:scallion_cut | prop_pot_merged_MAT_atlas_2 / scallion_cut (ear_01L) | depth 7 mm | 1 | 380 |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (head) | depth 7 mm | 2 | 432,456 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (upper_armL) | depth 7 mm | 1 | 86.5 |  |
| rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged_MAT_atlas_2 / seasoner (spine_01) | depth 7 mm | 1 | 172 |  |
| poke:rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (footR/shinL) | depth 7 mm | 1 | 28 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (toeR) | depth 7 mm | 1 | 128 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 1 | 232 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (forearmR/upper_armL) | depth 7 mm | 1 | 80.5 |  |
| poke:rat_rat | high | rat:blancher | rat:cracker_1 | blancher / cracker_1 (shinR/tail_01) | depth 7 mm | 2 | 90-92 |  |
| rat_prop | high | obj:pot | rat:peeler_2 | prop_pot_merged_MAT_atlas_2 / peeler_2 (hips) | depth 7 mm | 1 | 80 |  |
| poke:rat_prop | high | kitchen | rat:plater | kitchen_cabinets / plater (tail_05) | depth 5 mm | 5 | 77-81.5,95.5 |  |
| rat_rat | high | rat:blancher | rat:scorer | blancher / scorer (head/tail_01) | depth 7 mm | 1 | 60 |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (tail_01) | depth 6 mm | 4 | 224-228,272,604 |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (forearmL) | depth 7 mm | 1 | 348 |  |
| poke:held_vs_surface | high | misc:posters | obj:pot | ? / prop_pot_merged_MAT_atlas_2 | depth 6 mm | 2 | 90-90.4 |  |
| held_vs_holder | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (upper_armR) | depth 6 mm | 2 | 84-88 |  |
| rat_prop | high | obj:paring_knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (thighL) | depth 7 mm | 1 | 48 |  |
| rat_rat | high | rat:blancher | rat:cracker_1 | blancher / cracker_1 (shinR/tail_01) | depth 7 mm | 1 | 92 |  |
| rat_prop | high | obj:wok_eggs | rat:chef | scrambled_egg / chef (spine_01) | depth 7 mm | 1 | 428 |  |
| poke:rat_prop | high | obj:bowl_1 | rat:noodle_cook | bowl_1 / noodle_cook (hips) | depth 7 mm | 1 | 90 |  |
| needle:rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (tail_08) | depth 6 mm | 2 | 608-612 |  |
| rat_prop | high | obj:recipe_card | rat:porter_b | recipe_card / porter_b (hips) | depth 6 mm | 1 | 296 |  |
| rat_prop | high | obj:plate_egg | rat:chef | plate_egg / chef (spine_01) | depth 6 mm | 1 | 428 |  |
| needle:rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (tail_10) | depth 5 mm | 4 | 580,588,600-604 |  |
| poke:rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_13) | depth 6 mm | 2 | 29.5-30.5 |  |
| rat_prop | high | obj:towel | rat:scallion_cut | towel / scallion_cut (shinL) | depth 6 mm | 1 | 72 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (thighR) | depth 6 mm | 1 | 192 |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (upper_armR/ear_01R) | depth 6 mm | 1 | 440 |  |
| poke:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 4 | 27.4-30.5 |  |
| held_vs_surface | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 3 | 404-408,416 |  |
| rat_prop | high | misc:posters | rat:porter_a | ? / porter_a (spine_01) | depth 6 mm | 1 | 292 |  |
| rat_rat | high | rat:scallion_cut | rat:taster | scallion_cut / taster (head/ear_01R) | depth 6 mm | 1 | 576 |  |
| held_vs_holder | high | obj:plating_spider | rat:noodle_cook | dyn_spider_merged_MAT_atlas_2 / noodle_cook (head) | depth 6 mm | 2 | 344,356 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (head) | depth 6 mm | 1 | 380 |  |
| rat_prop | high | prop:prop_bowls | rat:plater | prop_bowls_merged_MAT_atlas_2 / plater (finger_4_02R) | depth 6 mm | 1 | 564 |  |
| rat_prop | high | prop:prop_serving_plate | rat:porter_a | prop_serving_plate_merged_MAT_atlas_2 / porter_a (tail_14) | depth 6 mm | 1 | 584 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 5 | 320-336 |  |
| held_vs_holder | high | obj:plating_spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 5 mm | 2 | 468-472 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_a_merged_MAT_atlas_2 / noodle_cook (upper_armR) | depth 6 mm | 1 | 29.5 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 2 | 264-268 |  |
| rat_prop | high | obj:tomato_3 | rat:noodle_cook | tom_scored_skin / noodle_cook (tail_14) | depth 6 mm | 1 | 84 |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (ear_01R) | depth 6 mm | 1 | 260 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (footL) | depth 5 mm | 2 | 404,464 |  |
| rat_prop | high | misc:letterboard | rat:porter_a | ? / porter_a (tail_11) | depth 6 mm | 1 | 600 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_b | peeler_2 / porter_b (upper_armL/tail_03) | depth 6 mm | 1 | 632 |  |
| needle:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 1 | 140 |  |
| poke:held_vs_surface | high | obj:pot | obj:salt | prop_pot_merged_MAT_atlas_2 / prop_salt_merged_FOOD_atlas_6 | depth 5 mm | 3 | 92.4-94.5 |  |
| held_vs_surface | high | obj:scallions | prop:prop_dish_rack | scal_whole_leaves / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 1 | 40 |  |
| rat_prop | high | prop:prop_board | rat:peeler_1 | prop_board_merged_MAT_atlas_2 / peeler_1 (upper_armL) | depth 5 mm | 1 | 636 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (footL) | depth 5 mm | 1 | 91.4 |  |
| needle:rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (handR) | depth 5 mm | 1 | 350 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (tail_08) | depth 5 mm | 1 | 0 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_MAT_atlas_2 / porter_b (tail_07) | depth 5 mm | 1 | 404 |  |
| rat_prop | high | obj:dish_whites | rat:taster | dish_whites / taster (tail_13) | depth 5 mm | 1 | 424 |  |
| poke:rat_prop | high | obj:carton | rat:blancher | carton / blancher (tail_08) | depth 5 mm | 1 | 86.5 |  |
| poke:rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (footL) | depth 5 mm | 1 | 91.4 |  |
| rat_prop | high | obj:oil_dish | rat:plater | oil_dish / plater (tail_03) | depth 5 mm | 1 | 492 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (forearmL) | depth 5 mm | 1 | 316 |  |
| rat_prop | high | obj:sponge | rat:plater | dyn_sponge_merged_MAT_atlas_2 / plater (thighR) | depth 5 mm | 1 | 484 |  |
| rat_prop | high | obj:spider | rat:porter_a | dyn_spider_merged_MAT_atlas_2 / porter_a (hips) | depth 5 mm | 2 | 12,28 |  |
| held_vs_holder | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 5 mm | 2 | 456-460 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_08) | depth 5 mm | 2 | 85,92 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (forearmR/forearmR) | depth 5 mm | 1 | 368 |  |
| rat_prop | high | obj:wok_spoon | rat:seasoner | spoon / seasoner (tail_01) | depth 5 mm | 1 | 580 |  |
| rat_prop | high | obj:tasting_spoon | rat:noodle_cook | tasting_spoon / noodle_cook (shinL) | depth 5 mm | 1 | 612 |  |
| held_vs_surface | high | obj:bowl_3 | obj:recipe_card | bowl_3 / recipe_card | depth 5 mm | 1 | 296 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (ear_01R) | depth 5 mm | 1 | 428 |  |
| rat_prop | high | obj:ice_bath | rat:plater | prop_ice_bath_merged_MAT_atlas_2 / plater (spine_01) | depth 5 mm | 1 | 516 |  |
| needle:held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / spider_basket | depth 5 mm | 1 | 350 |  |
| poke:held_vs_surface | high | obj:pot | prop:prop_mug | prop_pot_merged_MAT_atlas_2 / prop_mug_merged_MAT_atlas_2 | depth 4 mm | 2 | 81.4-81.5 |  |
| rat_prop | high | obj:plating_spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 5 mm | 1 | 464 |  |
| poke:rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (shinR) | depth 5 mm | 1 | 73.4 |  |
| poke:rat_prop | high | obj:spider | rat:porter_a | dyn_spider_merged_MAT_atlas_2 / porter_a (hips) | depth 5 mm | 1 | 28 |  |
| poke:rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (tail_05) | depth 5 mm | 1 | 92 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (tail_02) | depth 5 mm | 1 | 44 |  |
| rat_prop | high | prop:stand_chef | rat:chef | stand_chef_merged_MAT_atlas_2 / chef (tail_05) | depth 5 mm | 1 | 428 |  |
| rat_prop | high | prop:prop_mug | rat:scallion_cut | prop_mug_merged_MAT_atlas_2 / scallion_cut (shinL) | depth 5 mm | 1 | 680 |  |
| poke:rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (tail_01/shinL) | depth 5 mm | 1 | 95.5 |  |
| rat_prop | high | prop:prop_garlic | rat:chopper | prop_garlic_merged_FOOD_atlas_6 / chopper (thighL) | depth 5 mm | 1 | 48 |  |
| rat_prop | high | prop:prop_dish_rack | rat:noodle_cook | prop_dish_rack_merged_MAT_atlas_2 / noodle_cook (shinR) | depth 5 mm | 1 | 68 |  |
| poke:rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 5 mm | 1 | 73.4 |  |
| rat_prop | high | obj:compost | rat:porter_b | compost_bowl / porter_b (tail_14) | depth 4 mm | 1 | 396 |  |
| rat_prop | high | prop:prop_wine | rat:porter_b | prop_wine_merged_MAT_atlas_2 / porter_b (spine_01) | depth 4 mm | 1 | 400 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (tail_01/tail_01) | depth 4 mm | 1 | 404 |  |
| needle:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_a / seasoner (tail_05) | depth 4 mm | 1 | 592 |  |
| rat_rat | high | rat:cracker_1 | rat:noodle_cook | cracker_1 / noodle_cook (shinR/tail_03) | depth 4 mm | 1 | 16 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (tail_01) | depth 4 mm | 1 | 96 |  |
| held_vs_surface | high | obj:pot | prop:prop_mug | prop_pot_merged_MAT_atlas_2 / prop_mug_merged_MAT_atlas_2 | depth 4 mm | 1 | 392 |  |
| held_vs_surface | high | obj:compost | prop:prop_garlic | compost_bowl / prop_garlic_merged_FOOD_atlas_6 | depth 4 mm | 1 | 608 |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged_MAT_atlas_2 / porter_a (finger_1_02L) | depth 4 mm | 1 | 628 |  |
| poke:rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (thighL) | depth 4 mm | 1 | 85 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (thighR) | depth 4 mm | 1 | 87.5 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 4 mm | 1 | 92 |  |
| prop_prop | high | obj:plating_spider | obj:tomato_1 | dyn_spider_merged_MAT_atlas_2 / tom_scored_skin | depth 4 mm | 1 | 144 |  |
| rat_prop | high | kitchen | rat:chef | kitchen_cabinets / chef (toeL) | depth 4 mm | 1 | 456 |  |
| rat_rat | high | rat:plater | rat:taster | plater / taster (head/thighR) | depth 4 mm | 1 | 528 |  |
| rat_prop | high | prop:prop_garlic | rat:scorer | prop_garlic_merged_FOOD_atlas_6 / scorer (thighR) | depth 4 mm | 1 | 620 |  |
| poke:rat_prop | high | obj:egg_1 | rat:porter_b | egg_whole / porter_b (thighR) | depth 4 mm | 1 | 27.4 |  |
| poke:no_support | high | rat:noodle_cook |  |  |  | 7 | 91-95.5 |  |
| no_support | high | rat:noodle_cook |  |  |  | 3 | 92-100 |  |
| poke:no_support | high | rat:blancher |  |  |  | 2 | 73.4-74 |  |
| rat_stacked | high | rat:blancher | rat:noodle_cook |  | dist 0.03 m | 1 | 4 |  |
| no_support | high | rat:blancher |  |  |  | 1 | 72 |  |
| rat_stacked | high | rat:seasoner | rat:porter_a |  | dist 0.0389 m | 1 | 296 |  |
| poke:rat_prop | verify | kitchen | rat:noodle_cook | kitchen_wall / noodle_cook (forearmL) | depth 16 mm | 8 | 29.5,84.5-90.4 |  |
| poke:prop_prop | verify | kitchen | obj:plating_spider | kitchen_wall / spider_basket | depth 16 mm | 7 | 91-95.5 |  |
| rat_overlap | high | rat:cracker_1 | rat:peeler_2 |  | dist 0.0072 m | 1 | 336 |  |
| rat_overlap | high | rat:chef | rat:cracker_1 |  | dist 0.0364 m | 1 | 428 |  |
| rat_overlap | high | rat:blancher | rat:peeler_1 |  | dist 0.0332 m | 1 | 592 |  |
| prop_prop | verify | kitchen | obj:plating_spider | kitchen_wall / dyn_spider_merged_MAT_atlas_2 | depth 16 mm | 3 | 92-100 |  |
| poke:audit_stale_skin | high | rat:noodle_cook |  |  | dist 0.0364 m | 7 | 91-95.5 |  |
| audit_stale_skin | high | rat:noodle_cook |  |  | dist 0.0301 m | 3 | 92-100 |  |
| poke:audit_stale_skin | high | rat:blancher |  |  | dist 0.0229 m | 2 | 73.4-74 |  |
| audit_stale_skin | high | rat:blancher |  |  | dist 0.0226 m | 1 | 72 |  |

## Allowlisted
- prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (89)
- prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (115)
- prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (122)
- prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (48)
- prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (89)
- prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (89)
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
- prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:held_vs_surface obj:plating_spider / obj:pot: §gate (b): authored hand/tool contact only: tool tip in its vessel (15)
- needle:prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (115)
- needle:prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (107)
- held_vs_surface obj:bowl_1 / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
- prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:held_vs_surface obj:dish_whites / obj:scallions: §gate (b): authored hand/tool contact only: food in its vessel (2)
- held_vs_holder obj:dish_greens / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- held_vs_holder obj:oil_dish / rat:chef: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:rat_prop obj:dish_whites / rat:scallion_wash: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:held_vs_holder obj:carton / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:held_vs_surface obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (3)
- held_vs_holder obj:bowl_1 / rat:scallion_wash: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- held_vs_surface obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (17)
- rat_prop obj:egg_4 / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:egg_3 / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- needle:prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (16)
- held_vs_surface obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (2)
- poke:prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (4)
- needle:rat_rat rat:chef / rat:taster: paw-to-paw contact (hand-up / crew grip) (1)
- prop_prop obj:egg_1 / obj:ice_bath: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_surface obj:colander / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- poke:prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (9)
- rat_prop obj:tomato_3 / rat:scorer: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:egg_1 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:held_vs_holder obj:egg_2 / rat:cracker_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:rat_prop obj:egg_4 / rat:porter_b: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (3)
- prop_prop obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- rat_prop obj:egg_4 / rat:porter_b: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:ladle / rat:plater: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- prop_prop obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- rat_prop obj:skins_3 / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:rat_prop obj:spider / rat:plater: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:noodles / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- rat_prop obj:pot / rat:noodle_cook: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:tomato_1 / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop kitchen / obj:egg_4: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (22)
- prop_prop kitchen / obj:egg_3: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (22)
- prop_prop kitchen / obj:egg_1: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (22)
- prop_prop kitchen / obj:egg_2: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (22)
