# QA audit: dir_1fdb4ef_s4

- commit: `1fdb4ef HEAD`, quality=low, every 4 s over 0-710 s, cams default,counter; runtime 352 s
- **FAIL**: 449 open issue groups (rat_prop 156, needle:rat_float 1, rat_float 11, obj_float 3, poke:rat_prop 45, needle:rat_prop 20, poke:rat_float 2, rat_sunk 19, poke:rat_sunk 3, poke:held_vs_surface 8, held_vs_surface 26, rat_rat 39, needle:held_vs_surface 2, poke:obj_float 1, needle:held_vs_holder 3, held_vs_holder 46, prop_prop 24, poke:rat_rat 8, needle:prop_prop 4, poke:held_vs_holder 6, poke:prop_prop 6, needle:obj_float 1, poke:no_support 1, no_support 2, poke:rat_stacked 1, rat_overlap 6, poke:rat_overlap 1, poke:audit_stale_skin 2, audit_stale_skin 2); 85 allowlisted
- **DONE gate: NOT MET**: 190 episode failures {"visible >= 10 mm":157,"float/sunk >= 10 mm":20,"prop inside furniture":13}, render 0, page errors 0, director warnings 0, pokes not reacting 0 (full list: [gate_failures.md](gate_failures.md))
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=142,356,568, 82 samples through the break (issues tagged scenario); pokes cracker_2x1@77 platerx1@75 scallion_washx1@79 porter_bx1@28 porter_ax1@82 scorerx1@85 cracker_1x4@91
- contact sheets: [default 0-672](sheet_default_01.jpg) · [counter 0-672](sheet_counter_01.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 360 (plus 180 hidden ones ≥ 1 cm, 708 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | needle:rat_float | rat:noodle_cook | kitchen | 568-628 | 64 / 64 | 81 mm | default |  / kitchen_cabinets | [crop](episodes/01_needle-rat_float_rat-noodle_cook_kitchen_t628.jpg) |
| 2 | rat_prop | obj:bowl_1 | rat:scallion_cut | 572-592 | 24 / 24 | 50 mm | default | bowl_1 / scallion_cut (hips) | [crop](episodes/02_rat_prop_obj-bowl_1_rat-scallion_cut_t580.jpg) |
| 3 | poke:rat_float | rat:blancher | kitchen | 75.4-75.4 | 4 / 4 | 121 mm | default,wide |  / kitchen_cabinets | [crop](episodes/03_poke-rat_float_rat-blancher_kitchen_t75.4.jpg) |
| 4 | obj_float | obj:plate_egg |  | 440-708 | 272 / 272 | 12 mm | default |  | [crop](episodes/04_obj_float_obj-plate_egg__t708.jpg) |
| 5 | needle:rat_prop | obj:spider | rat:plater | 568-628 | 64 / 64 | 25 mm | default | spider_basket / plater (toeL) | [crop](episodes/05_needle-rat_prop_obj-spider_rat-plater_t568.jpg) |
| 6 | obj_float | obj:scallions |  | 48-60 | 16 / 16 | 46 mm | wide |  | [crop](episodes/06_obj_float_obj-scallions__t60.jpg) |
| 7 | rat_float | rat:noodle_cook | kitchen | 292-332 | 44 / 44 | 27 mm | default |  / kitchen_cabinets | [crop](episodes/07_rat_float_rat-noodle_cook_kitchen_t332.jpg) |
| 8 | needle:held_vs_holder | obj:egg_bowl | rat:chef | 356-416 | 60 / 64 | 21 mm | default | egg_bowl / chef (hips) | [crop](episodes/08_needle-held_vs_holder_obj-egg_bowl_rat-chef_t412.jpg) |
| 9 | rat_float | rat:noodle_cook | kitchen | 568-568 | 4 / 4 | 81 mm | default |  / kitchen_cabinets | [crop](episodes/09_rat_float_rat-noodle_cook_kitchen_t568.jpg) |
| 10 | rat_prop | obj:tasting_spoon | rat:taster | 476-564 | 48 / 92 | 17 mm | default | tasting_spoon / taster (hips) | [crop](episodes/10_rat_prop_obj-tasting_spoon_rat-taster_t564.jpg) |
| 11 | rat_rat | rat:porter_a | rat:porter_b | 4-12 | 12 / 12 | 31 mm | default,wide | porter_a / porter_b (hips/tail_01) | [crop](episodes/11_rat_rat_rat-porter_a_rat-porter_b_t12.jpg) |
| 12 | rat_float | rat:scallion_wash | kitchen | 600-600 | 4 / 4 | 52 mm | wide |  / kitchen_cabinets | [crop](episodes/12_rat_float_rat-scallion_wash_kitchen_t600.jpg) |
| 13 | rat_sunk | rat:seasoner | prop:props_glass_merged | 684-684 | 4 / 4 | 51 mm | default,counter,wide |  / props_glass_merged | [crop](episodes/13_rat_sunk_rat-seasoner_prop-props_glass_merged_t684.jpg) |
| 14 | rat_sunk | rat:blancher | prop:props_glass_merged | 92-92 | 4 / 4 | 50 mm | default,wide |  / props_glass_merged | [crop](episodes/14_rat_sunk_rat-blancher_prop-props_glass_merged_t92.jpg) |
| 15 | poke:rat_sunk | rat:blancher | prop:props_glass_merged | 92-93 | 4 / 5 | 50 mm | default,wide |  / props_glass_merged | [crop](episodes/15_poke-rat_sunk_rat-blancher_prop-props_glass_merged_t92.jpg) |
| 16 | rat_sunk | rat:peeler_2 | obj:tomato_1 | 184-184 | 4 / 4 | 50 mm | counter,wide |  / tom_peeling_skin | [crop](episodes/16_rat_sunk_rat-peeler_2_obj-tomato_1_t184.jpg) |
| 17 | needle:obj_float | obj:plate_egg |  | 568-628 | 64 / 64 | 12 mm | default |  | [crop](episodes/17_needle-obj_float_obj-plate_egg__t628.jpg) |
| 18 | needle:rat_prop | obj:wok_spoon | rat:cracker_1 | 572-628 | 60 / 60 | 13 mm | default,counter,wide | spoon / cracker_1 (shinR) | [crop](episodes/18_needle-rat_prop_obj-wok_spoon_rat-cracker_1_t628.jpg) |
| 19 | rat_prop | obj:spider | rat:plater | 560-568 | 12 / 12 | 25 mm | default | spider_basket / plater (toeL) | [crop](episodes/19_rat_prop_obj-spider_rat-plater_t568.jpg) |
| 20 | rat_rat | rat:porter_a | rat:seasoner | 296-308 | 12 / 16 | 24 mm | default,counter,wide | porter_a / seasoner (hips/thighL) | [crop](episodes/20_rat_rat_rat-porter_a_rat-seasoner_t308.jpg) |
| 21 | rat_rat | rat:blancher | rat:noodle_cook | 4-8 | 8 / 8 | 27 mm | default,wide | blancher / noodle_cook (thighL/hips) | [crop](episodes/21_rat_rat_rat-blancher_rat-noodle_cook_t8.jpg) |
| 22 | rat_prop | obj:tasting_spoon | rat:cracker_1 | 388-432 | 16 / 48 | 19 mm | default,wide | tasting_spoon / cracker_1 (thighR) | [crop](episodes/22_rat_prop_obj-tasting_spoon_rat-cracker_1_t400.jpg) |
| 23 | poke:prop_prop | kitchen | obj:plating_spider | 91.4-97.5 | 24 / 10.1 | 15 mm | default,wide | kitchen_wall / spider_basket | [crop](episodes/23_poke-prop_prop_kitchen_obj-plating_spider_t93.jpg) |
| 24 | rat_rat | rat:cracker_1 | rat:scallion_cut | 396-400 | 8 / 8 | 26 mm | default,wide | cracker_1 / scallion_cut (hips/thighL) | [crop](episodes/24_rat_rat_rat-cracker_1_rat-scallion_cut_t400.jpg) |
| 25 | rat_sunk | rat:porter_a | obj:bowl_3 | 392-392 | 4 / 4 | 36 mm | default,counter,wide |  | [crop](episodes/25_rat_sunk_rat-porter_a_obj-bowl_3_t392.jpg) |
| 26 | rat_prop | obj:bowl_3 | rat:plater | 440-440 | 4 / 4 | 36 mm | default,counter,wide | bowl_3 / plater (thighL) | [crop](episodes/26_rat_prop_obj-bowl_3_rat-plater_t440.jpg) |
| 27 | rat_sunk | rat:cracker_1 | obj:towel | 16-16 | 4 / 4 | 35 mm | wide |  | [crop](episodes/27_rat_sunk_rat-cracker_1_obj-towel_t16.jpg) |
| 28 | rat_rat | rat:seasoner | rat:taster | 436-440 | 8 / 8 | 24 mm | default,wide | seasoner / taster (thighL/thighR) | [crop](episodes/28_rat_rat_rat-seasoner_rat-taster_t436.jpg) |
| 29 | rat_sunk | rat:cracker_1 | obj:towel | 40-40 | 4 / 4 | 34 mm | wide |  | [crop](episodes/29_rat_sunk_rat-cracker_1_obj-towel_t40.jpg) |
| 30 | needle:rat_prop | obj:tasting_spoon | rat:scallion_cut | 356-416 | 64 / 64 | 8 mm | default | tasting_spoon / scallion_cut (shinR) |  |
| 31 | poke:rat_float | rat:blancher | kitchen | 96.5-97.5 | 8 / 5 | 24 mm | default,wide |  / kitchen_cabinets | [crop](episodes/30_poke-rat_float_rat-blancher_kitchen_t97.5.jpg) |
| 32 | rat_prop | kitchen | rat:porter_b | 28-48 | 12 / 24 | 19 mm | default,wide | kitchen_cabinets / porter_b (thighR) | [crop](episodes/31_rat_prop_kitchen_rat-porter_b_t32.jpg) |
| 33 | held_vs_holder | obj:spider | rat:blancher | 112-260 | 100 / 152 | 6 mm | default,wide,counter | dyn_spider_merged_MAT_atlas_2 / blancher (head) |  |
| 34 | rat_sunk | rat:seasoner | prop:props_glass_merged | 484-484 | 4 / 4 | 31 mm | default |  / props_glass_merged | [crop](episodes/32_rat_sunk_rat-seasoner_prop-props_glass_merged_t484.jpg) |
| 35 | needle:rat_prop | kitchen | rat:seasoner | 572-628 | 32 / 60 | 10 mm | wide,counter,default | kitchen_cabinets / seasoner (ear_01R) | [crop](episodes/33_needle-rat_prop_kitchen_rat-seasoner_t620.jpg) |
| 36 | rat_prop | obj:oil_dish | rat:cracker_1 | 428-432 | 8 / 8 | 19 mm | default,wide | oil_dish / cracker_1 (thighR) | [crop](episodes/34_rat_prop_obj-oil_dish_rat-cracker_1_t432.jpg) |
| 37 | rat_prop | obj:bowl_1 | rat:porter_a | 388-388 | 4 / 4 | 27 mm | default,counter,wide | bowl_1 / porter_a (hips) | [crop](episodes/35_rat_prop_obj-bowl_1_rat-porter_a_t388.jpg) |
| 38 | poke:rat_prop | kitchen | rat:porter_a | 77.4-82.5 | 20 / 9.1 | 12 mm | default,counter,wide | kitchen_counter / porter_a (toeR) | [crop](episodes/36_poke-rat_prop_kitchen_rat-porter_a_t77.5.jpg) |
| 39 | rat_rat | rat:seasoner | rat:taster | 172-172 | 4 / 4 | 26 mm | wide | seasoner / taster (spine_01/upper_armL) | [crop](episodes/37_rat_rat_rat-seasoner_rat-taster_t172.jpg) |
| 40 | poke:rat_prop | obj:oil_dish | rat:blancher | 29-29 | 4 / 4 | 26 mm | default,wide | oil_dish / blancher (forearmR) | [crop](episodes/38_poke-rat_prop_obj-oil_dish_rat-blancher_t29.jpg) |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (head) | depth 33 mm | 35 | 12,28,48,108,152,176,184,192,224,232,284… |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 27 mm | 63 | 0-4,16,96-332 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 25 mm | 71 | 0-48,56-72,84-96,108-124,136-164,452,460… |  |
| needle:rat_float | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | gap 81 mm | 16 | 568-628 |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | gap 81 mm | 14 | 8,104,292-332,568 |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 10 | 0-20,48-60 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (hips) | depth 50 mm | 7 | 492,572-592 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (spine_01) | depth 27 mm | 25 | 28.4-31.5,80.5-97.5 |  |
| needle:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 30 mm | 17 | 142-202,568 |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (thighR) | depth 38 mm | 3 | 120,532,600 |  |
| poke:rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 121 mm | 3 | 75.4,96.5-97.5 |  |
| rat_sunk | high | rat:cracker_1 | obj:towel |  | depth 35 mm | 2 | 16,40 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (hips) | depth 40 mm | 2 | 328,392 |  |
| rat_sunk | high | rat:seasoner | prop:props_glass_merged |  / props_glass_merged | depth 51 mm | 2 | 484,684 |  |
| poke:rat_sunk | high | rat:blancher | prop:props_glass_merged |  / props_glass_merged | depth 50 mm | 2 | 92-93 |  |
| poke:held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets / prop_pot_merged_MAT_atlas_2 | depth 30 mm | 11 | 87.5-97.5 |  |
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
| rat_prop | high | obj:bowl_1 | rat:seasoner | bowl_1 / seasoner (spine_02) | depth 38 mm | 1 | 632 |  |
| poke:rat_sunk | high | rat:porter_b | kitchen |  / kitchen_cabinets | depth 52 mm | 1 | 28.4 |  |
| poke:held_vs_surface | high | obj:bowl_1 | obj:pot | bowl_1 / prop_pot_merged_MAT_atlas_2 | depth 45 mm | 1 | 88.5 |  |
| poke:held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 38 mm | 1 | 88.5 |  |
| needle:rat_prop | high | obj:spider | rat:plater | spider_basket / plater (toeL) | depth 25 mm | 27 | 158-182,190-202,568-628 |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (hips/tail_01) | depth 31 mm | 6 | 4-12,28,368,676 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (spine_01) | depth 18 mm | 46 | 48-64,72-80,88-104,112,120,128-132,140,1… |  |
| rat_prop | high | obj:spider | rat:plater | spider_basket / plater (toeL) | depth 25 mm | 25 | 4-8,16-44,52-56,64-76,84,92,100,108,504,… |  |
| held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets / prop_pot_merged_MAT_atlas_2 | depth 31 mm | 3 | 92-100 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (tail_03) | depth 30 mm | 2 | 516,680 |  |
| rat_prop | high | kitchen | rat:plater | kitchen_cabinets / plater (tail_01) | depth 25 mm | 15 | 28,48,60,116,228,236,276,292,324,500,532… |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (finger_4_02R) | depth 19 mm | 31 | 12,28-32,40,48,60-64,80,88,96,108,120,12… |  |
| needle:held_vs_surface | high | obj:plating_spider | prop:stand_noodle_cook | dyn_spider_merged_MAT_atlas_2 / stand_noodle_cook_body | depth 24 mm | 15 | 360-416 |  |
| held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 29 mm | 1 | 88 |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_02) | depth 28 mm | 3 | 94.4-97.5 |  |
| obj_float | high | obj:plate_egg |  |  | gap 12 mm | 68 | 440-708 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (forearmR) | depth 27 mm | 7 | 356-360,368,376-380,428-432 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (thighL/hips) | depth 27 mm | 2 | 4-8 |  |
| poke:rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (thighR) | depth 25 mm | 8 | 28.4-31.5,80-87.5,95-96.5 |  |
| needle:rat_prop | high | obj:tomato_1 | rat:plater | tom_scored_skin / plater (tail_02) | depth 22 mm | 15 | 146-202 |  |
| rat_rat | high | rat:seasoner | rat:taster | seasoner / taster (spine_01/upper_armL) | depth 26 mm | 3 | 172,436-440 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (hips/thighL) | depth 26 mm | 3 | 352,396-400 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (hips) | depth 27 mm | 1 | 388 |  |
| poke:obj_float | high | obj:spider |  |  | gap 15 mm | 34 | 28.4-31.5,75.4-97.5 |  |
| needle:held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (hips) | depth 21 mm | 16 | 356-416 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeling_skin / peeler_2 (forearmR) | depth 26 mm | 2 | 184,192 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (forearmR) | depth 26 mm | 2 | 428-432 |  |
| poke:rat_prop | high | obj:oil_dish | rat:blancher | oil_dish / blancher (forearmR) | depth 26 mm | 1 | 29 |  |
| rat_float | high | rat:porter_b | kitchen |  / kitchen_cabinets | gap 26 mm | 1 | 376 |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (forearmL) | depth 23 mm | 8 | 352,360-368,424,436,448-452 |  |
| rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (head/hips) | depth 26 mm | 1 | 32 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_quartered_2_1 / chopper (spine_01) | depth 24 mm | 6 | 52,92-96,124,140,336 |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 25 mm | 3 | 492,504,516 |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (ear_01L) | depth 25 mm | 2 | 392-396 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 88 | 360-708 |  |
| held_vs_surface | high | obj:plating_spider | obj:spider | dyn_spider_merged_MAT_atlas_2 / spider_basket | depth 25 mm | 2 | 148,228 |  |
| rat_rat | high | rat:porter_a | rat:seasoner | porter_a / seasoner (hips/thighL) | depth 24 mm | 3 | 296,304-308 |  |
| poke:rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 24 mm | 2 | 80.5,91.4 |  |
| obj_float | high | obj:spider |  |  | gap 15 mm | 28 | 0-108 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (toeR) | depth 24 mm | 3 | 508,692,708 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (hips) | depth 24 mm | 3 | 372,380,436 |  |
| poke:rat_prop | high | obj:spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 18 mm | 20 | 28.4-31.5,75.4-85.5,91.4-92,96.5-97.5 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 216 |  |
| poke:rat_rat | high | rat:noodle_cook | rat:seasoner | noodle_cook / seasoner (thighL/hips) | depth 24 mm | 1 | 87.5 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 24 mm | 2 | 0-4 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 1 | 8 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 1 | 8 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 1 | 196 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (hips/forearmL) | depth 23 mm | 4 | 320,600,612,620 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 8 | 0-4,320-340 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 178 | 0-708 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (hips) | depth 23 mm | 4 | 360-368,420 |  |
| poke:rat_prop | high | obj:pot | rat:peeler_2 | prop_pot_merged_MAT_atlas_2 / peeler_2 (spine_01) | depth 22 mm | 5 | 77.4-80 |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (ear_01R) | depth 11 mm | 40 | 4-8,88,104,124,140-156,164-172,184,200-2… |  |
| rat_prop | high | obj:dish_greens | rat:seasoner | dish_greens / seasoner (hips) | depth 23 mm | 2 | 504,512 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (ear_01R) | depth 23 mm | 1 | 544 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 48 | 142-202,356-416,568-628 |  |
| needle:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_03) | depth 18 mm | 16 | 142-202 |  |
| needle:rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (shinR) | depth 18 mm | 16 | 356-416 |  |
| held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_whole_skin / scorer (ear_01R) | depth 23 mm | 2 | 16-20 |  |
| rat_sunk | high | rat:porter_a | obj:egg_bowl |  / egg_bowl | depth 23 mm | 1 | 380 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (tail_14) | depth 10 mm | 39 | 112-132,140-144,156-228,236,244-284 |  |
| held_vs_surface | high | kitchen | obj:bowl_1 | kitchen_counter / bowl_1 | depth 23 mm | 1 | 600 |  |
| rat_prop | high | obj:tomato_3 | rat:chopper | tom_peeled_flesh / chopper (ear_01R) | depth 22 mm | 3 | 300-304,336 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (thighR) | depth 19 mm | 12 | 348-352,388-392,400-424,432 |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 89 | 356-708 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (thighR) | depth 22 mm | 2 | 592,616 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (ear_01R) | depth 23 mm | 1 | 280 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 22 mm | 2 | 236-240 |  |
| held_vs_surface | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 22 mm | 1 | 300 |  |
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (thighR) | depth 19 mm | 9 | 8,20,32-36,104,140,160,212,576 |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_cabinets | depth 22 mm | 1 | 12 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 21 mm | 4 | 0-12 |  |
| held_vs_holder | high | obj:colander | rat:plater | prop_colander_merged_MAT_atlas_2 / plater (spine_02) | depth 21 mm | 3 | 436,480-484 |  |
| rat_rat | high | rat:noodle_cook | rat:plater | noodle_cook / plater (ear_01R/spine_02) | depth 21 mm | 2 | 0,612 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_01) | depth 21 mm | 2 | 352-356 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (hips) | depth 21 mm | 2 | 94.4-95 |  |
| poke:rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (thighR/hips) | depth 22 mm | 1 | 95 |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 90 | 0-64,420-708 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (hips) | depth 17 mm | 15 | 248,460-464,476,484,492,500,508,516,524,… |  |
| needle:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (finger_4_02R) | depth 11 mm | 33 | 142-150,158-162,174-178,190-194,360-364,… |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 21 mm | 2 | 132,140 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (thighL) | depth 21 mm | 1 | 68 |  |
| poke:held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 3 | 75.4-77.5 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (spine_01) | depth 20 mm | 2 | 16-20 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 2 | 128,144 |  |
| held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 1 | 76 |  |
| rat_prop | high | obj:towel | rat:cracker_1 | towel / cracker_1 (forearmL) | depth 17 mm | 12 | 0-16,32,40,252,260,320,328,676 |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 1 | 48 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_a_merged_MAT_atlas_2 / porter_b (ear_01L) | depth 20 mm | 3 | 40,64,552 |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 19 mm | 4 | 28-32,40-44 |  |
| rat_prop | high | obj:egg_2 | rat:porter_b | egg_whole / porter_b (spine_01) | depth 19 mm | 1 | 28 |  |
| rat_prop | high | obj:salt | rat:seasoner | prop_salt_merged_FOOD_atlas_6 / seasoner (spine_02) | depth 19 mm | 1 | 176 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (upper_armR) | depth 18 mm | 4 | 24,32-40 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (shinR/hips) | depth 19 mm | 1 | 40 |  |
| rat_rat | high | rat:blancher | rat:plater | blancher / plater (thighR/thighL) | depth 18 mm | 3 | 0,260-264 |  |
| rat_sunk | high | rat:blancher | prop:stand_reader |  / stand_reader_merged_MAT_atlas_2 | depth 19 mm | 1 | 684 |  |
| poke:rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (ear_01R) | depth 18 mm | 4 | 28.4-31.5 |  |
| poke:rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (ear_01L) | depth 18 mm | 4 | 28.4-31.5 |  |
| poke:rat_sunk | high | rat:scallion_cut | obj:dish_whites |  / fill | depth 19 mm | 1 | 94.4 |  |
| rat_float | high | rat:porter_a | kitchen |  / kitchen_counter | gap 18 mm | 3 | 296,388,408 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 28.4-31.5,75.4-97.5 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 4 | 24,32-40 |  |
| poke:held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (ear_01L) | depth 18 mm | 4 | 28.4-31.5 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 2 | 0-4 |  |
| prop_prop | high | kitchen | obj:noodle_clump_3 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 18 mm | 1 | 464 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 12 mm | 21 | 76-82.5,87.5-97.5 |  |
| poke:rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (head) | depth 18 mm | 2 | 86-87.5 |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (ear_01R) | depth 18 mm | 1 | 608 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (ear_01L) | depth 17 mm | 4 | 24,32-40 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (upper_armR/hips) | depth 17 mm | 2 | 428-432 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (thighR) | depth 18 mm | 1 | 96 |  |
| rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (spine_01) | depth 18 mm | 1 | 400 |  |
| held_vs_holder | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01R) | depth 18 mm | 1 | 156 |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (neck) | depth 11 mm | 21 | 4,12,20,44,68,84,96,112,124,144,208,316,… |  |
| needle:rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (shinR) | depth 13 mm | 15 | 572-628 |  |
| poke:rat_prop | high | obj:ice_bath | rat:blancher | prop_ice_bath_merged_MAT_atlas_2 / blancher (thighR) | depth 17 mm | 2 | 92-93.4 |  |
| needle:obj_float | high | obj:plate_egg |  |  | gap 12 mm | 16 | 568-628 |  |
| rat_rat | high | rat:blancher | rat:cracker_1 | blancher / cracker_1 (ear_01L/spine_02) | depth 17 mm | 1 | 16 |  |
| rat_sunk | high | rat:porter_b | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 17 mm | 1 | 64 |  |
| rat_prop | high | obj:ice_bath | rat:blancher | prop_ice_bath_merged_MAT_atlas_2 / blancher (thighR) | depth 17 mm | 1 | 92 |  |
| rat_prop | high | obj:salt | rat:taster | prop_salt_merged_FOOD_atlas_6 / taster (spine_01) | depth 17 mm | 1 | 172 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (footL) | depth 17 mm | 1 | 372 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 33 | 112-124,132-144,152-188,196-208,216-228,… |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (forearmL) | depth 17 mm | 1 | 256 |  |
| poke:held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 17 mm | 1 | 88.5 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_FOOD_atlas_6 / seasoner (head) | depth 16 mm | 2 | 172,184 |  |
| rat_rat | high | rat:scallion_cut | rat:seasoner | scallion_cut / seasoner (hips/head) | depth 17 mm | 1 | 504 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 12 mm | 16 | 142-202 |  |
| needle:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 32 | 356-416,568-628 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (spine_01/head) | depth 16 mm | 3 | 36,292,332 |  |
| rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (ear_01R/thighL) | depth 16 mm | 1 | 108 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (handL/head) | depth 16 mm | 3 | 8,332,372 |  |
| rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (spine_01) | depth 16 mm | 1 | 28 |  |
| rat_prop | high | obj:carton | rat:chopper | carton / chopper (forearmL) | depth 16 mm | 1 | 324 |  |
| poke:rat_prop | high | obj:brush | rat:scorer | brush / scorer (thighR) | depth 16 mm | 2 | 28.4-29 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (spine_01) | depth 15 mm | 4 | 296,308,612,620 |  |
| held_vs_holder | high | obj:scallions | rat:scallion_wash | scal_whole_leaves / scallion_wash (head) | depth 16 mm | 1 | 44 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (ear_01R) | depth 16 mm | 1 | 612 |  |
| rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (upper_armL/thighR) | depth 16 mm | 2 | 96,328 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (spine_02) | depth 15 mm | 2 | 100-104 |  |
| rat_prop | high | obj:oil_dish | rat:seasoner | oil_dish / seasoner (shinL) | depth 16 mm | 1 | 440 |  |
| held_vs_surface | high | obj:bowl_3 | obj:colander | bowl_3 / prop_colander_merged_MAT_atlas_2 | depth 16 mm | 1 | 480 |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (thighL) | depth 15 mm | 4 | 44-48,92,372 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (forearmR) | depth 15 mm | 2 | 604,620 |  |
| poke:rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (ear_01R/chest) | depth 16 mm | 1 | 31.5 |  |
| needle:held_vs_surface | high | kitchen | obj:plating_spider | kitchen_cabinets / spider_basket | depth 11 mm | 15 | 360-416 |  |
| rat_prop | high | obj:wok_eggs | rat:taster | scrambled_egg / taster (thighL) | depth 15 mm | 2 | 380,428 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (spine_02) | depth 15 mm | 1 | 340 |  |
| rat_float | high | rat:taster | prop:stand_chef |  / stand_chef_merged_MAT_atlas_2 | gap 15 mm | 2 | 384,428 |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (shinR/ear_01R) | depth 15 mm | 1 | 440 |  |
| poke:rat_prop | high | obj:towel | rat:cracker_1 | towel / cracker_1 (forearmL) | depth 14 mm | 4 | 28.4-31.5 |  |
| rat_sunk | high | rat:taster | obj:oil_dish |  | depth 15 mm | 1 | 436 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_scored_skin / chopper (forearmR) | depth 15 mm | 2 | 40,336 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_14) | depth 13 mm | 7 | 4-16,24,32,40 |  |
| rat_prop | high | prop:prop_crock | rat:scorer | prop_crock_merged_MAT_atlas_2 / scorer (thighL) | depth 15 mm | 1 | 316 |  |
| rat_sunk | high | rat:cracker_1 | obj:oil_dish |  | depth 15 mm | 1 | 368 |  |
| rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (ear_01L/hips) | depth 15 mm | 1 | 596 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (forearmL) | depth 15 mm | 1 | 80 |  |
| poke:rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (forearmL) | depth 15 mm | 1 | 80 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (head/ear_01L) | depth 15 mm | 1 | 87.5 |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (tail_06) | depth 13 mm | 6 | 36-40,100,308,316,324 |  |
| held_vs_surface | high | obj:bowl_3 | obj:recipe_card | bowl_3 / recipe_card | depth 15 mm | 1 | 296 |  |
| rat_rat | high | rat:porter_b | rat:seasoner | porter_b / seasoner (spine_01/ear_01L) | depth 15 mm | 1 | 660 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (thighL/ear_01L) | depth 14 mm | 3 | 344,360,368 |  |
| poke:held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 13 mm | 4 | 28.4-31.5 |  |
| rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (spine_02/ear_01L) | depth 14 mm | 1 | 620 |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (tail_01) | depth 11 mm | 11 | 144,336,348,448,456,464,540,564,640,692,… |  |
| poke:rat_prop | high | prop:prop_candle | rat:noodle_cook | candle_wax / noodle_cook (spine_01) | depth 14 mm | 2 | 86-87.5 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (chest) | depth 14 mm | 1 | 436 |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (neck) | depth 11 mm | 11 | 28.4,81.5-85.4,91.4-97.5 |  |
| needle:prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 16 | 568-628 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_quartered_1_2 / tom_quartered_0_1 | depth 13 mm | 3 | 328-336 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (toeR) | depth 12 mm | 6 | 29,77.4-82.5 |  |
| held_vs_surface | high | obj:carton | obj:scallions | carton / scal_whole_leaves | depth 13 mm | 1 | 28 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_2 | cracker_1 / peeler_2 (spine_01/spine_02) | depth 13 mm | 1 | 336 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (thighR) | depth 8 mm | 16 | 356-416 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01R) | depth 13 mm | 3 | 128-132,160 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 13 mm | 2 | 184-188 |  |
| needle:rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (footR) | depth 8 mm | 17 | 356-416,568 |  |
| rat_rat | high | rat:blancher | rat:taster | blancher / taster (thighR/tail_03) | depth 13 mm | 1 | 164 |  |
| rat_float | high | rat:taster | kitchen |  / kitchen_counter | gap 13 mm | 1 | 352 |  |
| rat_float | high | rat:cracker_1 | kitchen |  / kitchen_counter | gap 13 mm | 1 | 388 |  |
| rat_float | high | rat:plater | kitchen |  / kitchen_counter | gap 13 mm | 1 | 536 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (head/thighL) | depth 13 mm | 2 | 12,28 |  |
| rat_rat | high | rat:blancher | rat:seasoner | blancher / seasoner (ear_01L/spine_01) | depth 13 mm | 2 | 208,648 |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_counter | gap 13 mm | 1 | 64 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (hips) | depth 12 mm | 4 | 108,196,224,236 |  |
| rat_sunk | high | rat:seasoner | obj:salt |  / prop_salt_merged_MAT_atlas_2 | depth 13 mm | 1 | 176 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 3 | 608-616 |  |
| rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 13 mm | 1 | 364 |  |
| rat_prop | high | obj:tomato_3 | rat:scorer | tom_quartered_2_1 / scorer (hips) | depth 13 mm | 1 | 312 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (ear_01R/hips) | depth 13 mm | 1 | 92 |  |
| needle:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_11) | depth 12 mm | 4 | 158,166,190-194 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (shinL/hips) | depth 13 mm | 1 | 44 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_counter / spider_basket | depth 11 mm | 7 | 116,136,156,180,220,240,256 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footL) | depth 10 mm | 10 | 308,416,448,456,468,492,504,512,520,544 |  |
| rat_float | high | rat:scallion_cut | kitchen |  / kitchen_counter | gap 12 mm | 2 | 336,492 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 11 mm | 5 | 384,424-432,452 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_quartered_2_1 / chopper (head) | depth 12 mm | 1 | 340 |  |
| rat_prop | high | obj:egg_4 | rat:porter_b | egg_whole / porter_b (tail_13) | depth 12 mm | 1 | 396 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 11 mm | 5 | 368,468,520,528,536 |  |
| poke:rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 12 mm | 1 | 78.5 |  |
| poke:held_vs_holder | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (head) | depth 10 mm | 9 | 82.4-88.5 |  |
| poke:rat_prop | high | obj:pot | rat:scorer | prop_pot_merged_MAT_atlas_2 / scorer (hips) | depth 11 mm | 5 | 78.5-81.5 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (ear_01R/hips) | depth 12 mm | 1 | 92 |  |
| rat_sunk | high | rat:porter_a | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 1 | 412 |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter / peeler_1 (upper_armR) | depth 12 mm | 2 | 236,616 |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (shinR) | depth 11 mm | 4 | 372,408-412,420 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 6 | 36-40,68,112,144,208 |  |
| poke:rat_prop | high | obj:wok_spoon | rat:blancher | spoon / blancher (tail_01) | depth 11 mm | 2 | 85.4-85.5 |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (hips) | depth 12 mm | 1 | 432 |  |
| held_vs_holder | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (shinL) | depth 11 mm | 3 | 600-604,624 |  |
| poke:rat_prop | high | obj:towel | rat:scallion_wash | towel / scallion_wash (shoulderL) | depth 11 mm | 3 | 75.4,92-92.4 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (head) | depth 12 mm | 1 | 308 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (finger_1_02L) | depth 11 mm | 4 | 296-300,308-312 |  |
| poke:held_vs_holder | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (head) | depth 11 mm | 3 | 75.4-77.4 |  |
| held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 11 mm | 1 | 88 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_b | noodle_cook / porter_b (tail_01/tail_11) | depth 11 mm | 1 | 8 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 1 | 304 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_b | egg_bowl / porter_b (head) | depth 11 mm | 1 | 320 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (shinL) | depth 11 mm | 3 | 192,268,276 |  |
| held_vs_holder | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (head) | depth 11 mm | 2 | 76,104 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:chopper | prop_fruit_bowl_merged_MAT_atlas_2 / chopper (spine_02) | depth 11 mm | 1 | 324 |  |
| rat_prop | high | obj:recipe_card | rat:peeler_1 | recipe_card / peeler_1 (spine_01) | depth 11 mm | 1 | 632 |  |
| poke:rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (head/finger_4_02R) | depth 11 mm | 1 | 86 |  |
| rat_prop | high | obj:compost | rat:blancher | compost_bowl / blancher (shoulderL) | depth 11 mm | 2 | 128,168 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (thighR) | depth 11 mm | 2 | 464,480 |  |
| rat_sunk | high | rat:blancher | obj:knife |  / dyn_knife_merged_MAT_atlas_2 | depth 11 mm | 1 | 60 |  |
| rat_prop | high | obj:colander | rat:cracker_1 | colander_body / cracker_1 (spine_02) | depth 11 mm | 1 | 480 |  |
| poke:rat_prop | high | obj:scallions | rat:blancher | scal_whole_band / blancher (thighR) | depth 11 mm | 1 | 31.5 |  |
| prop_prop | high | kitchen | obj:egg_4 | kitchen_cabinets / egg_whole | depth 11 mm | 1 | 28 |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (head/head) | depth 11 mm | 1 | 620 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (spine_02) | depth 11 mm | 1 | 176 |  |
| rat_prop | high | prop:stand_chef | rat:noodle_cook | stand_chef_merged_MAT_atlas_2 / noodle_cook (head) | depth 11 mm | 1 | 612 |  |
| poke:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (ear_01R) | depth 10 mm | 3 | 86-88.5 |  |
| rat_prop | high | obj:scallions | rat:scallion_cut | scal_whole_band / scallion_cut (spine_02) | depth 11 mm | 1 | 64 |  |
| held_vs_surface | high | obj:carton | obj:knife | carton / dyn_knife_merged_MAT_atlas_2 | depth 11 mm | 1 | 316 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged_MAT_atlas_2 / porter_a (spine_02) | depth 11 mm | 1 | 380 |  |
| rat_prop | high | misc:letterboard | rat:peeler_2 | ? / peeler_2 (tail_14) | depth 10 mm | 4 | 584-596 |  |
| rat_prop | high | prop:stand_porters_group | rat:peeler_1 | stand_porter_a_merged_MAT_atlas_2 / peeler_1 (head) | depth 11 mm | 1 | 608 |  |
| prop_prop | high | obj:noodles | prop:prop_dish_rack | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_dish_rack_merged_MAT_atlas_2 | depth 10 mm | 1 | 408 |  |
| rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (upper_armL/hips) | depth 10 mm | 1 | 520 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (shinR) | depth 8 mm | 8 | 136,172,192,200,260,272,280-284 |  |
| prop_prop | high | kitchen | obj:egg_3 | kitchen_cabinets / egg_whole | depth 10 mm | 1 | 28 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (finger_1_02L) | depth 10 mm | 3 | 16,300,336 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (thighR) | depth 9 mm | 6 | 340,352-364,396 |  |
| needle:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 3 | 158,190-194 |  |
| poke:prop_prop | high | kitchen | obj:egg_4 | kitchen_counter / egg_whole | depth 10 mm | 2 | 28.4-29 |  |
| needle:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 16 | 568-628 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (thighL) | depth 10 mm | 1 | 312 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (upper_armR/thighL) | depth 10 mm | 1 | 676 |  |
| rat_prop | high | prop:stand_reader | rat:blancher | stand_reader_merged_MAT_atlas_2 / blancher (shinR) | depth 10 mm | 1 | 684 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (upper_armR) | depth 10 mm | 2 | 324-328 |  |
| held_vs_surface | high | obj:egg_3 | obj:scallions | egg_whole / scal_whole_leaves | depth 10 mm | 1 | 28 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / spider_basket | depth 9 mm | 4 | 340,348-352,360 |  |
| held_vs_holder | high | obj:plate_egg | rat:taster | plate_egg / taster (shoulderL) | depth 10 mm | 1 | 432 |  |
| held_vs_surface | high | obj:scallions | prop:stand_porters_group | scal_whole_leaves / stand_porter_a_merged_MAT_atlas_2 | depth 9 mm | 2 | 40-44 |  |
| poke:prop_prop | high | kitchen | obj:egg_3 | kitchen_counter / egg_whole | depth 9 mm | 2 | 28.4-29 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_03) | depth 10 mm | 1 | 36 |  |
| rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (upper_armL) | depth 9 mm | 3 | 28,40-44 |  |
| rat_prop | high | prop:prop_serving_plate | rat:porter_a | prop_serving_plate_merged_MAT_atlas_2 / porter_a (footL) | depth 9 mm | 2 | 584,596 |  |
| rat_prop | high | prop:prop_wine | rat:chopper | prop_wine_merged_MAT_atlas_2 / chopper (spine_02) | depth 10 mm | 1 | 316 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (footR) | depth 10 mm | 1 | 92.4 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (thighR) | depth 9 mm | 2 | 376-380 |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (toeR) | depth 8 mm | 4 | 24,36,196,316 |  |
| prop_prop | high | kitchen | obj:egg_1 | kitchen_cabinets / egg_whole | depth 9 mm | 1 | 28 |  |
| held_vs_holder | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (forearmR) | depth 9 mm | 1 | 336 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (head) | depth 9 mm | 1 | 380 |  |
| rat_prop | high | prop:prop_mug | rat:scallion_wash | prop_mug_merged_MAT_atlas_2 / scallion_wash (chest) | depth 9 mm | 1 | 628 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 8 mm | 6 | 0-20 |  |
| held_vs_surface | high | obj:spider | obj:tomato_2 | spider_basket / tom_scored_skin | depth 9 mm | 1 | 168 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_a | stand_porter_a_merged_MAT_atlas_2 / porter_a (head) | depth 9 mm | 1 | 408 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 9 mm | 1 | 93.4 |  |
| rat_prop | high | obj:sponge | rat:plater | dyn_sponge_merged_MAT_atlas_2 / plater (thighR) | depth 9 mm | 2 | 432,472 |  |
| held_vs_surface | high | kitchen | obj:carton | kitchen_cabinets / carton | depth 9 mm | 1 | 28 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01R) | depth 9 mm | 1 | 88 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 9 mm | 2 | 296-300 |  |
| rat_rat | high | rat:blancher | rat:scorer | blancher / scorer (ear_01L/tail_01) | depth 9 mm | 1 | 60 |  |
| rat_prop | high | obj:pot | rat:peeler_1 | prop_pot_merged_MAT_atlas_2 / peeler_1 (neck) | depth 9 mm | 1 | 76 |  |
| poke:rat_prop | high | obj:pot | rat:peeler_1 | prop_pot_merged_MAT_atlas_2 / peeler_1 (neck) | depth 9 mm | 1 | 76 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:blancher | tasting_spoon / blancher (tail_01) | depth 9 mm | 1 | 93 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 6 | 0-20 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 9 mm | 1 | 28 |  |
| rat_prop | high | obj:oil_dish | rat:scallion_cut | oil_dish / scallion_cut (shinR) | depth 9 mm | 1 | 404 |  |
| rat_prop | high | prop:prop_pepper | rat:plater | prop_pepper_merged_MAT_atlas_2 / plater (thighL) | depth 9 mm | 1 | 500 |  |
| rat_prop | high | obj:compost | rat:cracker_1 | compost_bowl / cracker_1 (head) | depth 9 mm | 1 | 124 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (thighR) | depth 9 mm | 1 | 276 |  |
| needle:rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (tail_14) | depth 8 mm | 2 | 576,604 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 6 | 0-20 |  |
| rat_prop | high | obj:pot | rat:peeler_2 | prop_pot_merged_MAT_atlas_2 / peeler_2 (hips) | depth 8 mm | 1 | 80 |  |
| rat_prop | high | obj:egg_3 | rat:porter_b | egg_whole / porter_b (tail_11) | depth 8 mm | 1 | 396 |  |
| poke:held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 3 | 29-31.5 |  |
| poke:rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01R) | depth 8 mm | 2 | 87.5-88.5 |  |
| rat_prop | high | misc:posters | rat:seasoner | ? / seasoner (ear_01L) | depth 8 mm | 1 | 4 |  |
| rat_prop | high | misc:letterboard | rat:porter_a | ? / porter_a (tail_11) | depth 8 mm | 1 | 600 |  |
| poke:rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (upper_armL) | depth 8 mm | 1 | 28.4 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 7 mm | 5 | 312,328-340 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 8 mm | 1 | 268 |  |
| held_vs_surface | high | obj:carton | obj:pot | carton / prop_pot_merged_MAT_atlas_2 | depth 8 mm | 1 | 400 |  |
| poke:rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (toeL) | depth 8 mm | 1 | 87.5 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_25 / peeler_1 (head) | depth 8 mm | 1 | 268 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (thighR) | depth 8 mm | 1 | 448 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (toeL) | depth 8 mm | 2 | 396,464 |  |
| needle:rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (tail_10) | depth 6 mm | 8 | 142,588,600-616,624 |  |
| rat_prop | high | prop:prop_mug | rat:scallion_cut | prop_mug_merged_MAT_atlas_2 / scallion_cut (shinL) | depth 8 mm | 1 | 680 |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (head) | depth 7 mm | 2 | 260,660 |  |
| held_vs_surface | high | obj:carton | obj:egg_1 | carton / egg_whole | depth 8 mm | 1 | 48 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 1 | 24 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_08) | depth 6 mm | 6 | 85.5,92-97.5 |  |
| rat_prop | high | prop:stand_blancher | rat:plater | stand_blancher_body / plater (footR) | depth 7 mm | 1 | 564 |  |
| poke:rat_prop | high | misc:posters | rat:seasoner | ? / seasoner (ear_01R) | depth 7 mm | 1 | 96.5 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (toeR) | depth 7 mm | 2 | 128,212 |  |
| poke:prop_prop | high | kitchen | obj:egg_1 | kitchen_counter / egg_whole | depth 7 mm | 2 | 29-31.5 |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (head) | depth 7 mm | 2 | 432,456 |  |
| poke:rat_prop | high | prop:prop_board | rat:noodle_cook | prop_board_merged_MAT_atlas_2 / noodle_cook (tail_03) | depth 7 mm | 1 | 78.5 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 1 | 232 |  |
| rat_rat | high | rat:blancher | rat:peeler_1 | blancher / peeler_1 (thighR/tail_03) | depth 7 mm | 1 | 632 |  |
| poke:rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_13) | depth 6 mm | 4 | 28.4-31.5 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_25 / peeler_1 (head) | depth 7 mm | 1 | 268 |  |
| rat_prop | high | prop:prop_wine | rat:porter_b | prop_wine_merged_MAT_atlas_2 / porter_b (spine_01) | depth 7 mm | 1 | 400 |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (forearmL) | depth 7 mm | 1 | 348 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_FOOD_atlas_16 / porter_b (tail_14) | depth 7 mm | 1 | 404 |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (tail_01) | depth 6 mm | 4 | 224-228,272,604 |  |
| poke:rat_prop | high | obj:scallions | rat:scallion_cut | scallions / scallion_cut (spine_02) | depth 7 mm | 1 | 78 |  |
| rat_prop | high | obj:wok_eggs | rat:chef | scrambled_egg / chef (spine_01) | depth 7 mm | 1 | 428 |  |
| rat_prop | high | obj:plate_egg | rat:porter_a | plate_egg / porter_a (tail_01) | depth 7 mm | 1 | 596 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:porter_b | prop_scallion_dishes_merged_MAT_atlas_2 / porter_b (head) | depth 7 mm | 1 | 692 |  |
| poke:rat_prop | high | obj:bowl_1 | rat:noodle_cook | bowl_1 / noodle_cook (shinR) | depth 7 mm | 1 | 88.5 |  |
| held_vs_holder | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (upper_armR) | depth 6 mm | 2 | 84-88 |  |
| needle:rat_prop | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (ear_01R) | depth 6 mm | 3 | 572,608-612 |  |
| held_vs_holder | high | obj:ladle | rat:plater | dyn_ladle_merged_MAT_atlas_2 / plater (head) | depth 6 mm | 2 | 536,560 |  |
| rat_rat | high | rat:cracker_1 | rat:scorer | cracker_1 / scorer (tail_08/thighR) | depth 6 mm | 1 | 48 |  |
| rat_prop | high | obj:sponge | rat:blancher | dyn_sponge_merged_MAT_atlas_2 / blancher (thighL) | depth 6 mm | 1 | 64 |  |
| rat_prop | high | obj:plate_egg | rat:chef | plate_egg / chef (spine_01) | depth 6 mm | 1 | 428 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (shinL) | depth 6 mm | 2 | 85.5-86 |  |
| rat_prop | high | prop:prop_bowls | rat:plater | prop_bowls_merged_MAT_atlas_2 / plater (finger_4_02R) | depth 6 mm | 1 | 564 |  |
| rat_prop | high | misc:posters | rat:porter_a | ? / porter_a (spine_01) | depth 6 mm | 1 | 292 |  |
| rat_prop | high | prop:prop_serving_plate | rat:seasoner | prop_serving_plate_merged_MAT_atlas_2 / seasoner (tail_14) | depth 6 mm | 1 | 436 |  |
| poke:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 4 | 28.4-31.5 |  |
| poke:held_vs_surface | high | obj:pot | obj:salt | prop_pot_merged_MAT_atlas_2 / prop_salt_merged_FOOD_atlas_6 | depth 5 mm | 4 | 92.4-94.4 |  |
| rat_prop | high | obj:pot | rat:scallion_cut | prop_pot_merged_MAT_atlas_2 / scallion_cut (ear_01R) | depth 6 mm | 1 | 380 |  |
| rat_prop | high | prop:prop_serving_plate | rat:scallion_cut | prop_serving_plate_merged_MAT_atlas_2 / scallion_cut (tail_10) | depth 6 mm | 1 | 400 |  |
| needle:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 1 | 142 |  |
| needle:rat_prop | high | prop:stand_blancher | rat:plater | stand_blancher_body / plater (tail_14) | depth 5 mm | 3 | 146-154 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 5 | 320-336 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (head) | depth 5 mm | 2 | 352,428 |  |
| held_vs_holder | high | obj:plating_spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 5 mm | 2 | 468-472 |  |
| rat_prop | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (head) | depth 6 mm | 1 | 420 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 2 | 264-268 |  |
| held_vs_holder | high | obj:plating_spider | rat:noodle_cook | dyn_spider_merged_MAT_atlas_2 / noodle_cook (head) | depth 5 mm | 2 | 344,356 |  |
| rat_prop | high | obj:tomato_3 | rat:noodle_cook | tom_scored_skin / noodle_cook (tail_14) | depth 6 mm | 1 | 84 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (forearmR/forearmR) | depth 6 mm | 1 | 368 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 2 | 92-92.4 |  |
| rat_prop | high | obj:wok | rat:taster | prop_wok_merged_MAT_atlas_2 / taster (head) | depth 6 mm | 1 | 356 |  |
| poke:rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (thighL/tail_07) | depth 6 mm | 1 | 92.4 |  |
| needle:held_vs_holder | high | obj:plating_spider | rat:noodle_cook | dyn_spider_merged_MAT_atlas_2 / noodle_cook (head) | depth 6 mm | 1 | 356 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 4 mm | 5 | 84,232,280,288,312 |  |
| poke:held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (spine_02) | depth 5 mm | 2 | 28.4-29 |  |
| held_vs_surface | high | obj:scallions | prop:prop_dish_rack | scal_whole_leaves / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 1 | 40 |  |
| held_vs_holder | high | obj:compost | rat:peeler_2 | compost_bowl / peeler_2 (ear_01R) | depth 5 mm | 1 | 620 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (footL) | depth 5 mm | 1 | 91.4 |  |
| held_vs_surface | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 2 | 68,416 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_MAT_atlas_2 / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 2 | 92,384 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (tail_08) | depth 5 mm | 1 | 0 |  |
| rat_prop | high | obj:towel | rat:blancher | towel / blancher (hips) | depth 5 mm | 1 | 16 |  |
| poke:rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (footL) | depth 5 mm | 1 | 91.4 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:noodle_cook | tom_scored_skin / noodle_cook (tail_07) | depth 5 mm | 1 | 82.4 |  |
| needle:rat_prop | high | obj:wok | rat:taster | prop_wok_merged_MAT_atlas_2 / taster (head) | depth 5 mm | 1 | 356 |  |
| rat_prop | high | obj:spider | rat:porter_b | dyn_spider_merged_MAT_atlas_2 / porter_b (shoulderR) | depth 5 mm | 1 | 12 |  |
| held_vs_holder | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 5 mm | 2 | 456-460 |  |
| rat_rat | high | rat:cracker_1 | rat:noodle_cook | cracker_1 / noodle_cook (footL/tail_05) | depth 5 mm | 1 | 16 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (forearmL) | depth 5 mm | 1 | 24 |  |
| rat_prop | high | obj:tasting_spoon | rat:porter_a | tasting_spoon / porter_a (tail_07) | depth 5 mm | 1 | 4 |  |
| rat_prop | high | obj:wok_spoon | rat:seasoner | spoon / seasoner (tail_01) | depth 5 mm | 1 | 580 |  |
| rat_prop | high | prop:prop_mug | rat:peeler_1 | prop_mug_merged_MAT_atlas_2 / peeler_1 (shinR) | depth 5 mm | 1 | 596 |  |
| rat_prop | high | obj:ice_bath | rat:plater | prop_ice_bath_merged_MAT_atlas_2 / plater (spine_01) | depth 5 mm | 1 | 516 |  |
| poke:rat_rat | high | rat:noodle_cook | rat:scallion_wash | noodle_cook / scallion_wash (tail_05/footR) | depth 5 mm | 1 | 29 |  |
| poke:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 4 mm | 3 | 30.5,75.4,84.5 |  |
| rat_prop | high | obj:spider | rat:porter_a | dyn_spider_merged_MAT_atlas_2 / porter_a (hips) | depth 5 mm | 1 | 28 |  |
| rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (forearmL) | depth 5 mm | 1 | 88 |  |
| rat_rat | high | rat:plater | rat:taster | plater / taster (head/thighR) | depth 5 mm | 1 | 528 |  |
| poke:rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (forearmL) | depth 5 mm | 1 | 83 |  |
| poke:rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (tail_05) | depth 5 mm | 1 | 92 |  |
| rat_prop | high | prop:stand_chef | rat:chef | stand_chef_merged_MAT_atlas_2 / chef (tail_05) | depth 5 mm | 1 | 428 |  |
| held_vs_surface | high | obj:compost | prop:prop_garlic | compost_bowl / prop_garlic_merged_FOOD_atlas_6 | depth 5 mm | 1 | 608 |  |
| rat_prop | high | obj:recipe_card | rat:chopper | recipe_card / chopper (shinR) | depth 5 mm | 1 | 660 |  |
| needle:rat_prop | high | misc:posters | rat:seasoner | ? / seasoner (ear_01L) | depth 5 mm | 1 | 194 |  |
| needle:rat_prop | high | kitchen | rat:plater | kitchen_cabinets / plater (tail_14) | depth 4 mm | 2 | 576,616 |  |
| rat_prop | high | obj:egg_1 | rat:blancher | egg_cracked / blancher (tail_14) | depth 4 mm | 1 | 168 |  |
| rat_prop | high | obj:compost | rat:porter_b | compost_bowl / porter_b (tail_14) | depth 4 mm | 1 | 396 |  |
| needle:rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (tail_14) | depth 4 mm | 1 | 142 |  |
| rat_rat | high | rat:blancher | rat:peeler_2 | blancher / peeler_2 (head/shinL) | depth 4 mm | 1 | 60 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (tail_01) | depth 4 mm | 1 | 96 |  |
| rat_prop | high | prop:prop_oil | rat:blancher | prop_oil_merged_MAT_atlas_2 / blancher (thighR) | depth 4 mm | 1 | 160 |  |
| rat_prop | high | obj:tasting_spoon | rat:plater | tasting_spoon / plater (shinL) | depth 4 mm | 1 | 520 |  |
| prop_prop | high | obj:plating_spider | obj:tomato_1 | dyn_spider_merged_MAT_atlas_2 / tom_scored_skin | depth 4 mm | 1 | 144 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (forearmL) | depth 4 mm | 1 | 316 |  |
| held_vs_surface | high | obj:pot | prop:prop_fruit_bowl | prop_pot_merged_MAT_atlas_2 / prop_fruit_bowl_merged_MAT_atlas_2 | depth 4 mm | 1 | 400 |  |
| rat_prop | high | obj:dish_whites | rat:taster | dish_whites / taster (tail_14) | depth 4 mm | 1 | 424 |  |
| rat_prop | high | kitchen | rat:chef | kitchen_cabinets / chef (toeL) | depth 4 mm | 1 | 456 |  |
| poke:rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (tail_08) | depth 4 mm | 1 | 28.4 |  |
| rat_prop | high | obj:recipe_card | rat:porter_b | recipe_card / porter_b (hips) | depth 4 mm | 1 | 296 |  |
| poke:no_support | high | rat:noodle_cook |  |  |  | 10 | 91.4-97.5 |  |
| no_support | high | rat:noodle_cook |  |  |  | 3 | 92-100 |  |
| no_support | high | rat:blancher |  |  |  | 1 | 72 |  |
| poke:rat_stacked | high | rat:scallion_wash | rat:porter_b |  | dist 0.0377 m | 1 | 92.4 |  |
| poke:prop_prop | verify | kitchen | obj:plating_spider | kitchen_wall / spider_basket | depth 16 mm | 9 | 91.4-97.5 |  |
| rat_overlap | high | rat:porter_a | rat:porter_b |  | dist 0.0341 m | 2 | 12,368 |  |
| rat_overlap | high | rat:seasoner | rat:porter_a |  | dist 0.0266 m | 2 | 296,308 |  |
| rat_overlap | high | rat:blancher | rat:plater |  | dist 0.0342 m | 1 | 260 |  |
| rat_overlap | high | rat:cracker_1 | rat:peeler_2 |  | dist 0.0091 m | 1 | 336 |  |
| rat_overlap | high | rat:cracker_1 | rat:scallion_cut |  | dist 0.0335 m | 1 | 396 |  |
| rat_overlap | high | rat:chef | rat:cracker_1 |  | dist 0.0364 m | 1 | 428 |  |
| poke:rat_overlap | high | rat:blancher | rat:porter_a |  | dist 0.0349 m | 1 | 86 |  |
| prop_prop | verify | kitchen | obj:plating_spider | kitchen_wall / spider_basket | depth 16 mm | 3 | 92-100 |  |
| poke:held_vs_surface | verify | kitchen | obj:carton | kitchen_wall / carton | depth 5 mm | 2 | 29-31.5 |  |
| poke:audit_stale_skin | high | rat:noodle_cook |  |  | dist 0.0282 m | 10 | 91.4-97.5 |  |
| audit_stale_skin | high | rat:noodle_cook |  |  | dist 0.0301 m | 3 | 92-100 |  |
| audit_stale_skin | high | rat:blancher |  |  | dist 0.0227 m | 1 | 72 |  |
| poke:audit_stale_skin | high | rat:blancher |  |  | dist 0.0224 m | 1 | 75.4 |  |

## Allowlisted
- prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (92)
- prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (115)
- prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (122)
- prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (48)
- prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (92)
- prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (92)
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
- rat_prop obj:dish_whites / rat:chef: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (115)
- needle:prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (110)
- prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- held_vs_holder obj:dish_greens / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- held_vs_holder obj:oil_dish / rat:chef: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:rat_prop obj:tomato_1 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:bowl_1 / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
- needle:prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- rat_prop obj:oil_dish / rat:taster: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (17)
- rat_prop obj:egg_1 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:egg_4 / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:egg_3 / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (1)
- poke:rat_prop obj:egg_2 / rat:cracker_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- rat_prop obj:bowl_3 / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:carton / rat:chopper: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (12)
- poke:prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (4)
- held_vs_surface obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (2)
- poke:rat_prop obj:bowl_3 / rat:noodle_cook: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:egg_4 / rat:porter_b: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:ladle / rat:plater: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:held_vs_surface obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- poke:held_vs_surface obj:dish_whites / obj:scallions: §gate (b): authored hand/tool contact only: food in its vessel (2)
- held_vs_holder obj:egg_1 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (3)
- prop_prop obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- poke:prop_prop obj:bowl_2 / obj:plating_spider: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- prop_prop obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- rat_prop obj:skins_3 / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:noodles / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- poke:rat_prop obj:dish_whites / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:plating_spider / obj:pot: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- needle:rat_prop obj:spider / rat:blancher: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:tomato_1 / rat:peeler_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop kitchen / obj:egg_1: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (24)
- prop_prop kitchen / obj:egg_2: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (24)
- prop_prop kitchen / obj:egg_3: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (24)
- prop_prop kitchen / obj:egg_4: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (24)
