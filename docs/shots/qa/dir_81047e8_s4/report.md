# QA audit: dir_81047e8_s4

- commit: `81047e8 HEAD`, quality=low, every 4 s over 0-700 s, cams default,counter; runtime 331 s
- **FAIL**: 478 open issue groups (rat_prop 185, needle:prop_prop 6, needle:held_vs_surface 4, obj_float 3, poke:rat_prop 55, rat_sunk 23, rat_float 5, poke:rat_sunk 5, poke:rat_float 3, needle:rat_prop 21, held_vs_surface 25, needle:rat_rat 7, rat_rat 39, poke:prop_prop 6, poke:obj_float 1, held_vs_holder 41, prop_prop 22, poke:rat_rat 8, poke:held_vs_surface 8, needle:held_vs_holder 1, poke:held_vs_holder 4, needle:obj_float 1, rat_stacked 1, poke:rat_stacked 1, rat_overlap 2, poke:rat_overlap 1); 79 allowlisted
- **DONE gate: NOT MET**: 204 episode failures {"visible >= 10 mm":164,"float/sunk >= 10 mm":25,"prop inside furniture":15}, render 0, page errors 0, director warnings 0, pokes not reacting 0 (full list: [gate_failures.md](gate_failures.md))
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=140,350,560, 82 samples through the break (issues tagged scenario); pokes cracker_2x1@76 platerx1@73 scallion_washx1@78 porter_bx1@27 porter_ax1@81 scorerx1@84 cracker_1x4@89
- contact sheets: [default 0-672](sheet_default_01.jpg) · [counter 0-672](sheet_counter_01.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 350 (plus 213 hidden ones ≥ 1 cm, 740 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | obj_float | obj:plate_egg |  | 416-696 | 284 / 284 | 12 mm | default |  | [crop](episodes/01_obj_float_obj-plate_egg__t696.jpg) |
| 2 | needle:rat_rat | rat:plater | rat:porter_a | 560-620 | 64 / 64 | 26 mm | default,wide | plater / porter_a (hips/thighL) | [crop](episodes/02_needle-rat_rat_rat-plater_rat-porter_a_t604.jpg) |
| 3 | rat_prop | obj:bowl_2 | rat:chopper | 552-612 | 64 / 64 | 25 mm | default | bowl_2 / chopper (hips) | [crop](episodes/03_rat_prop_obj-bowl_2_rat-chopper_t552.jpg) |
| 4 | obj_float | obj:scallions |  | 48-60 | 16 / 16 | 46 mm | wide |  | [crop](episodes/04_obj_float_obj-scallions__t60.jpg) |
| 5 | needle:rat_prop | obj:bowl_2 | rat:chopper | 560-620 | 64 / 64 | 20 mm | default | bowl_2 / chopper (thighL) | [crop](episodes/05_needle-rat_prop_obj-bowl_2_rat-chopper_t584.jpg) |
| 6 | needle:rat_prop | obj:bowl_1 | rat:scallion_cut | 560-620 | 64 / 64 | 16 mm | default,wide | bowl_1 / scallion_cut (hips) | [crop](episodes/06_needle-rat_prop_obj-bowl_1_rat-scallion_cut_t560.jpg) |
| 7 | rat_sunk | rat:plater | kitchen | 508-508 | 4 / 4 | 58 mm | default,counter,wide |  / kitchen_cabinets | [crop](episodes/07_rat_sunk_rat-plater_kitchen_t508.jpg) |
| 8 | needle:rat_rat | rat:chef | rat:chopper | 354-410 | 60 / 60 | 14 mm | default,wide | chef / chopper (thighR/upper_armL) | [crop](episodes/08_needle-rat_rat_rat-chef_rat-chopper_t394.jpg) |
| 9 | rat_prop | obj:bowl_2 | rat:blancher | 616-628 | 16 / 16 | 27 mm | default,wide,counter | bowl_2 / blancher (ear_01L) | [crop](episodes/09_rat_prop_obj-bowl_2_rat-blancher_t616.jpg) |
| 10 | rat_sunk | rat:peeler_1 | obj:bowl_2 | 572-572 | 4 / 4 | 52 mm | default,counter,wide |  | [crop](episodes/10_rat_sunk_rat-peeler_1_obj-bowl_2_t572.jpg) |
| 11 | rat_prop | obj:pot | rat:noodle_cook | 316-352 | 28 / 40 | 19 mm | default,wide | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | [crop](episodes/11_rat_prop_obj-pot_rat-noodle_cook_t336.jpg) |
| 12 | rat_prop | obj:bowl_2 | rat:seasoner | 588-588 | 4 / 4 | 50 mm | default,counter,wide | bowl_2 / seasoner (head) | [crop](episodes/12_rat_prop_obj-bowl_2_rat-seasoner_t588.jpg) |
| 13 | rat_prop | obj:bowl_1 | rat:chopper | 548-548 | 4 / 4 | 50 mm | default | bowl_1 / chopper (upper_armL) | [crop](episodes/13_rat_prop_obj-bowl_1_rat-chopper_t548.jpg) |
| 14 | needle:obj_float | obj:plate_egg |  | 560-620 | 64 / 64 | 12 mm | default |  | [crop](episodes/14_needle-obj_float_obj-plate_egg__t620.jpg) |
| 15 | rat_sunk | rat:porter_a | obj:wok | 360-360 | 4 / 4 | 49 mm | default,wide |  / prop_wok_merged_MAT_atlas_2 | [crop](episodes/15_rat_sunk_rat-porter_a_obj-wok_t360.jpg) |
| 16 | rat_prop | obj:bowl_2 | rat:peeler_1 | 612-612 | 4 / 4 | 48 mm | default | bowl_2 / peeler_1 (upper_armL) | [crop](episodes/16_rat_prop_obj-bowl_2_rat-peeler_1_t612.jpg) |
| 17 | rat_prop | obj:bowl_1 | rat:scallion_cut | 472-472 | 4 / 4 | 48 mm | default | bowl_1 / scallion_cut (tail_01) | [crop](episodes/17_rat_prop_obj-bowl_1_rat-scallion_cut_t472.jpg) |
| 18 | poke:rat_prop | kitchen | rat:noodle_cook | 73.4-95.5 | 52 / 26.1 | 13 mm | default,wide | kitchen_counter / noodle_cook (upper_armL) | [crop](episodes/18_poke-rat_prop_kitchen_rat-noodle_cook_t85.jpg) |
| 19 | rat_prop | kitchen | rat:plater | 400-404 | 8 / 8 | 33 mm | default,wide | kitchen_cabinets / plater (tail_06) | [crop](episodes/19_rat_prop_kitchen_rat-plater_t404.jpg) |
| 20 | rat_prop | kitchen | rat:blancher | 16-32 | 8 / 20 | 32 mm | wide,default | kitchen_cabinets / blancher (head) | [crop](episodes/20_rat_prop_kitchen_rat-blancher_t24.jpg) |
| 21 | rat_prop | obj:bowl_2 | rat:blancher | 580-600 | 20 / 24 | 18 mm | default,wide | bowl_2 / blancher (ear_01L) | [crop](episodes/21_rat_prop_obj-bowl_2_rat-blancher_t580.jpg) |
| 22 | rat_sunk | rat:scorer | obj:compost | 32-32 | 4 / 4 | 40 mm | default |  / compost_bowl | [crop](episodes/22_rat_sunk_rat-scorer_obj-compost_t32.jpg) |
| 23 | rat_prop | kitchen | rat:noodle_cook | 4-8 | 8 / 8 | 28 mm | default,wide | kitchen_cabinets / noodle_cook (tail_03) | [crop](episodes/23_rat_prop_kitchen_rat-noodle_cook_t8.jpg) |
| 24 | rat_prop | obj:bowl_1 | rat:scallion_cut | 552-568 | 20 / 20 | 17 mm | default,wide | bowl_1 / scallion_cut (thighR) | [crop](episodes/24_rat_prop_obj-bowl_1_rat-scallion_cut_t564.jpg) |
| 25 | needle:rat_prop | kitchen | rat:seasoner | 144-200 | 56 / 60 | 10 mm | default,counter,wide | kitchen_cabinets / seasoner (ear_01L) | [crop](episodes/25_needle-rat_prop_kitchen_rat-seasoner_t176.jpg) |
| 26 | rat_rat | rat:cracker_1 | rat:taster | 320-344 | 20 / 28 | 17 mm | default,wide | cracker_1 / taster (thighL/thighL) | [crop](episodes/26_rat_rat_rat-cracker_1_rat-taster_t320.jpg) |
| 27 | held_vs_surface | kitchen | obj:spider | 220-236 | 8 / 20 | 24 mm | default,wide | kitchen_counter / dyn_spider_merged_MAT_atlas_2 | [crop](episodes/27_held_vs_surface_kitchen_obj-spider_t228.jpg) |
| 28 | needle:rat_prop | obj:tasting_spoon | rat:scallion_cut | 350-410 | 64 / 64 | 8 mm | default | tasting_spoon / scallion_cut (shinR) |  |
| 29 | held_vs_surface | kitchen | obj:wok_spoon | 416-416 | 4 / 4 | 33 mm | default | kitchen_counter / spoon | [crop](episodes/28_held_vs_surface_kitchen_obj-wok_spoon_t416.jpg) |
| 30 | poke:rat_prop | misc:letterboard | rat:chopper | 73.4-95.5 | 44 / 26.1 | 10 mm | default,wide,counter | ? / chopper (head) | [crop](episodes/29_poke-rat_prop_misc-letterboard_rat-chopper_t92.4.jpg) |
| 31 | rat_sunk | rat:chopper | obj:bowl_1 | 548-548 | 4 / 4 | 33 mm | counter,wide |  / fill | [crop](episodes/30_rat_sunk_rat-chopper_obj-bowl_1_t548.jpg) |
| 32 | rat_rat | rat:porter_a | rat:porter_b | 8-32 | 12 / 28 | 19 mm | default,wide | porter_a / porter_b (finger_3_01R/spine_01) | [crop](episodes/31_rat_rat_rat-porter_a_rat-porter_b_t32.jpg) |
| 33 | rat_prop | obj:bowl_3 | rat:porter_a | 308-308 | 4 / 4 | 32 mm | default,counter,wide | bowl_3 / porter_a (ear_01R) | [crop](episodes/32_rat_prop_obj-bowl_3_rat-porter_a_t308.jpg) |
| 34 | rat_prop | obj:oil_dish | rat:cracker_1 | 328-344 | 16 / 20 | 16 mm | default,wide | oil_dish / cracker_1 (shinL) | [crop](episodes/33_rat_prop_obj-oil_dish_rat-cracker_1_t332.jpg) |
| 35 | rat_rat | rat:scallion_cut | rat:scallion_wash | 76-76 | 4 / 4 | 29 mm | wide | scallion_cut / scallion_wash (head/hips) | [crop](episodes/34_rat_rat_rat-scallion_cut_rat-scallion_wash_t76.jpg) |
| 36 | rat_prop | obj:bowl_3 | rat:scallion_cut | 384-384 | 4 / 4 | 29 mm | default,counter,wide | bowl_3 / scallion_cut (thighR) | [crop](episodes/35_rat_prop_obj-bowl_3_rat-scallion_cut_t384.jpg) |
| 37 | rat_prop | kitchen | rat:scorer | 32-36 | 8 / 8 | 20 mm | default | kitchen_counter / scorer (head) | [crop](episodes/36_rat_prop_kitchen_rat-scorer_t32.jpg) |
| 38 | rat_sunk | rat:blancher | obj:wok | 84-84 | 4 / 4 | 28 mm | default |  / prop_wok_merged_MAT_atlas_2 | [crop](episodes/37_rat_sunk_rat-blancher_obj-wok_t84.jpg) |
| 39 | poke:rat_prop | obj:egg_bowl | rat:blancher | 76.4-78.5 | 12 / 6.1 | 16 mm | default | egg_bowl / blancher (hips) | [crop](episodes/38_poke-rat_prop_obj-egg_bowl_rat-blancher_t78.4.jpg) |
| 40 | rat_sunk | rat:scallion_cut | obj:bowl_1 | 472-472 | 4 / 4 | 27 mm | counter,wide |  | [crop](episodes/39_rat_sunk_rat-scallion_cut_obj-bowl_1_t472.jpg) |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (head) | depth 32 mm | 96 | 0,16,24,32,88-100,108,140,148,168,180,18… |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (tail_03) | depth 28 mm | 49 | 4-8,84-100,112-116,128,136,144-152,172-2… |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 27 mm | 57 | 0-4,16,96-308 |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 22 mm | 52 | 320-328,336-344,352-460,468-504,512-536,… |  |
| needle:prop_prop | high | obj:tomato_1 | prop:stand_blancher | tom_blanched_skin / stand_blancher_body | depth 34 mm | 15 | 144-200 |  |
| needle:held_vs_surface | high | obj:spider | prop:stand_blancher | spider_basket / stand_blancher_body | depth 34 mm | 15 | 144-200 |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 10 | 0-20,48-60 |  |
| rat_prop | high | kitchen | rat:plater | kitchen_cabinets / plater (tail_06) | depth 33 mm | 12 | 244,400-404,472,480,500,508-512,532,540,… |  |
| poke:rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (shinL) | depth 36 mm | 8 | 89.4-93 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (tail_01) | depth 48 mm | 7 | 372,472,552-568 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (thighR) | depth 35 mm | 4 | 284,308,372,592 |  |
| rat_prop | high | obj:bowl_2 | rat:seasoner | bowl_2 / seasoner (head) | depth 50 mm | 3 | 164,588,636 |  |
| rat_prop | high | obj:bowl_1 | rat:seasoner | bowl_1 / seasoner (spine_01) | depth 36 mm | 2 | 164,608 |  |
| rat_sunk | high | rat:seasoner | prop:props_glass_merged |  / props_glass_merged | depth 50 mm | 2 | 184-188 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (thighR) | depth 42 mm | 2 | 272,368 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (ear_01L) | depth 46 mm | 2 | 272,292 |  |
| rat_sunk | high | rat:plater | kitchen |  / kitchen_cabinets | depth 58 mm | 2 | 408,508 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_wash | bowl_3 / scallion_wash (shinR) | depth 49 mm | 2 | 568,612 |  |
| rat_prop | high | prop:stand_blancher | rat:porter_b | stand_blancher_body / porter_b (ear_01R) | depth 34 mm | 1 | 12 |  |
| rat_float | high | rat:porter_b | kitchen |  / kitchen_counter | gap 39 mm | 1 | 24 |  |
| rat_sunk | high | rat:scorer | obj:compost |  / compost_bowl | depth 40 mm | 1 | 32 |  |
| rat_sunk | high | rat:porter_a | prop:props_glass_merged |  / props_glass_merged | depth 50 mm | 1 | 36 |  |
| rat_sunk | high | rat:blancher | obj:compost |  / compost_bowl | depth 44 mm | 1 | 112 |  |
| rat_sunk | high | rat:peeler_1 | obj:tomato_3 |  / tom_blanched_skin | depth 49 mm | 1 | 244 |  |
| rat_sunk | high | rat:scorer | obj:tomato_3 |  / tom_quartered_3_1 | depth 49 mm | 1 | 292 |  |
| rat_sunk | high | rat:scorer | obj:tomato_1 |  / tom_halved_1_1 | depth 52 mm | 1 | 308 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (shinL) | depth 35 mm | 1 | 352 |  |
| rat_sunk | high | rat:porter_a | obj:wok |  / prop_wok_merged_MAT_atlas_2 | depth 49 mm | 1 | 360 |  |
| rat_float | high | rat:porter_b | obj:compost |  / compost_contents | gap 46 mm | 1 | 376 |  |
| rat_float | high | rat:taster | kitchen |  / kitchen_counter | gap 47 mm | 1 | 400 |  |
| rat_prop | high | obj:bowl_1 | rat:chopper | bowl_1 / chopper (upper_armL) | depth 50 mm | 1 | 548 |  |
| rat_sunk | high | rat:peeler_1 | obj:bowl_2 |  | depth 52 mm | 1 | 572 |  |
| rat_sunk | high | rat:porter_a | prop:prop_letterboard |  / prop_letterboard_merged_MAT_atlas_2 | depth 35 mm | 1 | 576 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_1 | bowl_2 / peeler_1 (upper_armL) | depth 48 mm | 1 | 612 |  |
| poke:rat_sunk | high | rat:noodle_cook | misc:posters |  | depth 59 mm | 1 | 74 |  |
| poke:rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 50 mm | 1 | 94.5 |  |
| needle:rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (head) | depth 36 mm | 1 | 350 |  |
| held_vs_surface | high | kitchen | obj:wok_spoon | kitchen_counter / spoon | depth 33 mm | 1 | 416 |  |
| rat_sunk | high | rat:chopper | obj:bowl_1 |  / fill | depth 33 mm | 1 | 548 |  |
| held_vs_surface | high | obj:bowl_1 | obj:dish_whites | bowl_1 / dish_whites | depth 33 mm | 1 | 372 |  |
| needle:rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (hips/thighL) | depth 26 mm | 16 | 560-620 |  |
| poke:rat_float | high | rat:noodle_cook | kitchen |  / kitchen_counter | gap 30 mm | 1 | 73.4 |  |
| rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (hips) | depth 25 mm | 16 | 552-612 |  |
| poke:rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (hips) | depth 29 mm | 4 | 78.5-80.5 |  |
| rat_prop | high | obj:bowl_2 | rat:blancher | bowl_2 / blancher (ear_01L) | depth 27 mm | 10 | 564,580-592,600,616-628 |  |
| needle:rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 24 mm | 16 | 350-410 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (thighR) | depth 29 mm | 2 | 364,384 |  |
| rat_rat | high | rat:scallion_cut | rat:scallion_wash | scallion_cut / scallion_wash (head/hips) | depth 29 mm | 1 | 76 |  |
| poke:prop_prop | high | kitchen | obj:egg_4 | kitchen_cabinets / egg_whole | depth 29 mm | 1 | 27.4 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_counter / dyn_spider_merged_MAT_atlas_2 | depth 24 mm | 14 | 100-104,124,140-144,164,180-188,204,220-… |  |
| obj_float | high | obj:plate_egg |  |  | gap 12 mm | 71 | 416-696 |  |
| rat_sunk | high | rat:blancher | obj:wok |  / prop_wok_merged_MAT_atlas_2 | depth 28 mm | 1 | 84 |  |
| rat_sunk | high | rat:peeler_1 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 28 mm | 1 | 576 |  |
| rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (ear_01R) | depth 17 mm | 31 | 12,28-32,40,272-276,288,296,312-316,324-… |  |
| rat_sunk | high | rat:scallion_cut | obj:bowl_1 |  | depth 27 mm | 2 | 372,472 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 12 mm | 47 | 44,52-72,80,88-104,112-124,132-168,176,1… |  |
| rat_sunk | high | rat:porter_a | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 27 mm | 1 | 376 |  |
| poke:obj_float | high | obj:spider |  |  | gap 15 mm | 34 | 27.4-30.5,73.4-95.5 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (spine_01) | depth 26 mm | 2 | 316,336 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (tail_03) | depth 24 mm | 7 | 40,100,168,180,208,220,676 |  |
| rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (spine_01) | depth 26 mm | 1 | 368 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (hips) | depth 24 mm | 5 | 348-356,364,412 |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 24 mm | 4 | 468-472,480-484 |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (footR) | depth 14 mm | 35 | 4,32,48-52,60-64,72-80,88,108,120,128,14… |  |
| rat_rat | high | rat:cracker_1 | rat:plater | cracker_1 / plater (hips/forearmR) | depth 25 mm | 1 | 460 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 90 | 340-696 |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (ear_01L) | depth 25 mm | 1 | 372 |  |
| rat_prop | high | obj:spider | rat:noodle_cook | spider_basket / noodle_cook (ear_01L) | depth 25 mm | 1 | 0 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 24 mm | 4 | 172,180,212,252 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (hips) | depth 25 mm | 1 | 68 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (thighL) | depth 20 mm | 16 | 560-620 |  |
| rat_rat | high | rat:scallion_cut | rat:seasoner | scallion_cut / seasoner (spine_01/ear_01R) | depth 24 mm | 2 | 488,664 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 180-184 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 220-224 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 260-264 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 160 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 200 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 240 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 24 mm | 2 | 0-4 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 1 | 8 |  |
| rat_sunk | high | rat:porter_a | kitchen |  / kitchen_cabinets | depth 24 mm | 1 | 356 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 175 | 0-696 |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (spine_01/spine_01) | depth 21 mm | 9 | 8-12,20,28-32,348,548,648,656 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (hips) | depth 24 mm | 1 | 336 |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (forearmR) | depth 23 mm | 3 | 93-95.5 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_cabinets / porter_a (ear_01L) | depth 23 mm | 2 | 27.4-28 |  |
| rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (thighR) | depth 11 mm | 38 | 0,32-36,96,248,256,264,296,304-308,316,3… |  |
| poke:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (hips/upper_armR) | depth 22 mm | 5 | 80.5-81.5,91.4-92 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 7 | 0-4,300-316 |  |
| held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 1 | 16 |  |
| poke:rat_rat | high | rat:blancher | rat:cracker_2 | blancher / cracker_2 (shinR/hips) | depth 23 mm | 2 | 73.4-74 |  |
| obj_float | high | obj:spider |  |  | gap 15 mm | 25 | 0-96 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (hips/upper_armR) | depth 22 mm | 4 | 60,80,92,108 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 48 | 140-200,350-410,560-620 |  |
| rat_prop | high | obj:colander | rat:porter_a | colander_body / porter_a (hips) | depth 23 mm | 1 | 464 |  |
| rat_prop | high | obj:dish_greens | rat:peeler_1 | dish_greens / peeler_1 (thighR) | depth 23 mm | 1 | 580 |  |
| needle:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_03) | depth 18 mm | 16 | 140-200 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (spine_01) | depth 22 mm | 3 | 336-344 |  |
| poke:rat_prop | high | obj:wok | rat:blancher | prop_wok_merged_MAT_atlas_2 / blancher (hips) | depth 22 mm | 4 | 83.5-85 |  |
| poke:held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 22 mm | 3 | 76.4-77 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (thighL) | depth 23 mm | 1 | 92 |  |
| rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (spine_01) | depth 22 mm | 3 | 68,76,380 |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 87 | 352-696 |  |
| poke:held_vs_surface | high | obj:bowl_1 | obj:pot | bowl_1 / prop_pot_merged_MAT_atlas_2 | depth 22 mm | 2 | 76.5-77 |  |
| rat_prop | high | obj:dish_whites | rat:blancher | dish_whites / blancher (shinR) | depth 22 mm | 1 | 60 |  |
| rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (head/spine_02) | depth 22 mm | 1 | 416 |  |
| needle:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (spine_01) | depth 17 mm | 16 | 140-200 |  |
| poke:rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (shinR) | depth 21 mm | 3 | 79-79.5,89.4 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 21 mm | 4 | 0-12 |  |
| poke:held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 6 | 73.4-76.5,90 |  |
| held_vs_holder | high | obj:colander | rat:plater | prop_colander_merged_MAT_atlas_2 / plater (spine_02) | depth 21 mm | 3 | 416,460-464 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (head) | depth 21 mm | 2 | 8,20 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (tail_14/spine_01) | depth 22 mm | 1 | 8 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | depth 19 mm | 9 | 16,316,324-344,352 |  |
| rat_prop | high | obj:spider | rat:blancher | spider_basket / blancher (thighL) | depth 21 mm | 2 | 40,676 |  |
| poke:rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 20 mm | 5 | 84.4-85,91-91.4 |  |
| poke:rat_prop | high | obj:carton | rat:blancher | carton / blancher (hips) | depth 21 mm | 3 | 28,73.4-74 |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 90 | 0-52,392,400-696 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (thighR) | depth 21 mm | 1 | 292 |  |
| held_vs_surface | high | obj:egg_bowl | obj:oil_dish | egg_bowl / oil_dish | depth 21 mm | 1 | 336 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (thighL) | depth 21 mm | 2 | 420,460 |  |
| rat_prop | high | prop:prop_candle | rat:scallion_cut | candle_wax / scallion_cut (hips) | depth 21 mm | 1 | 664 |  |
| rat_prop | high | prop:stand_ladle | rat:plater | stand_ladle_body / plater (ear_01L) | depth 21 mm | 1 | 500 |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (head) | depth 20 mm | 3 | 32-36,48 |  |
| poke:rat_prop | high | obj:egg_2 | rat:blancher | egg_whole / blancher (hips) | depth 20 mm | 3 | 28,73.4-74 |  |
| held_vs_holder | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (upper_armL) | depth 20 mm | 2 | 580,600 |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 2 | 48,64 |  |
| rat_prop | high | obj:egg_4 | rat:blancher | egg_whole / blancher (thighL) | depth 21 mm | 1 | 28 |  |
| needle:rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (hips) | depth 16 mm | 16 | 560-620 |  |
| rat_prop | high | obj:spider | rat:plater | spider_basket / plater (toeL) | depth 19 mm | 5 | 64,92,484,544-548 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 1 | 100 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 1 | 128 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (hips) | depth 20 mm | 1 | 368 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (spine_01) | depth 20 mm | 2 | 364,404 |  |
| poke:rat_prop | high | obj:egg_4 | rat:blancher | egg_whole / blancher (thighL) | depth 20 mm | 1 | 28 |  |
| needle:rat_prop | high | obj:tomato_1 | rat:blancher | tom_blanched_skin / blancher (tail_11) | depth 19 mm | 4 | 144-156 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (thighR) | depth 20 mm | 2 | 94.5-95.5 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (spine_01/ear_01L) | depth 20 mm | 1 | 404 |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_cabinets | depth 20 mm | 1 | 28 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_halved_1_1 / chopper (spine_02) | depth 20 mm | 1 | 316 |  |
| poke:rat_sunk | high | rat:porter_b | kitchen |  / kitchen_cabinets | depth 20 mm | 1 | 28 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:blancher | egg_bowl / blancher (thighR) | depth 19 mm | 5 | 76.4-78.5 |  |
| rat_sunk | high | rat:peeler_2 | kitchen |  / kitchen_counter | depth 20 mm | 1 | 576 |  |
| rat_prop | high | prop:prop_mug | rat:porter_a | prop_mug_merged_MAT_atlas_2 / porter_a (thighL) | depth 19 mm | 3 | 280-284,308 |  |
| rat_prop | high | obj:colander | rat:cracker_1 | prop_colander_merged_MAT_atlas_2 / cracker_1 (spine_01) | depth 20 mm | 1 | 460 |  |
| rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (forearmL/hips) | depth 20 mm | 1 | 500 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 9 mm | 31 | 0-4,16-20,32,40-44,80-84,96,112,124,140-… |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (spine_02) | depth 19 mm | 1 | 316 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (spine_02) | depth 19 mm | 1 | 244 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (thighL/thighL) | depth 17 mm | 9 | 88,140,320-336,344,416 |  |
| needle:rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (thighL) | depth 16 mm | 11 | 354-366,374-382,390-394,406-410 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (ear_01R) | depth 18 mm | 3 | 24-28,36 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (shinR) | depth 17 mm | 6 | 328-336,344,408-412 |  |
| needle:prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 9 mm | 32 | 350-410,560-620 |  |
| needle:rat_rat | high | rat:chef | rat:chopper | chef / chopper (thighR/upper_armL) | depth 14 mm | 15 | 354-410 |  |
| rat_prop | high | obj:oil_dish | rat:scallion_cut | oil_dish / scallion_cut (forearmR) | depth 19 mm | 2 | 376-380 |  |
| rat_prop | high | obj:oil_dish | rat:seasoner | oil_dish / seasoner (shinR) | depth 19 mm | 2 | 412-416 |  |
| rat_rat | high | rat:peeler_1 | rat:seasoner | peeler_1 / seasoner (thighR/forearmR) | depth 19 mm | 1 | 196 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (thighL) | depth 17 mm | 7 | 20,276-292,308 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_2 | cracker_1 / peeler_2 (ear_01R/spine_01) | depth 19 mm | 1 | 44 |  |
| poke:rat_prop | high | kitchen | rat:noodle_cook | kitchen_counter / noodle_cook (upper_armL) | depth 13 mm | 18 | 73.4-74,82-95.5 |  |
| rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged_ICE_cubes / seasoner (shoulderL) | depth 18 mm | 2 | 184-188 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (thighR) | depth 14 mm | 14 | 352,364-404,412,432 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 27.4-30.5,73.4-95.5 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (head) | depth 18 mm | 3 | 24-28,36 |  |
| rat_prop | high | obj:recipe_card | rat:blancher | recipe_card / blancher (spine_01) | depth 18 mm | 2 | 556,664 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (upper_armR/spine_02) | depth 18 mm | 2 | 87.5-91 |  |
| prop_prop | high | kitchen | obj:noodle_clump_3 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 18 mm | 1 | 444 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 12 mm | 21 | 75.5-94.5 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (forearmL) | depth 18 mm | 2 | 476,692 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (shinR) | depth 18 mm | 3 | 404-412 |  |
| poke:held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (ear_01R) | depth 18 mm | 3 | 28-30.5 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 1 | 0 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (tail_01) | depth 18 mm | 1 | 436 |  |
| poke:rat_sunk | high | rat:scallion_cut | obj:dish_whites |  | depth 18 mm | 1 | 93 |  |
| rat_prop | high | obj:towel | rat:cracker_1 | towel / cracker_1 (forearmL) | depth 14 mm | 12 | 0-16,32,40,164,236,256,632,648 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_halved_1_1 / scorer (ear_01R) | depth 18 mm | 2 | 8,308 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged_MAT_atlas_2 / porter_a (thighR) | depth 18 mm | 1 | 360 |  |
| poke:held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 17 mm | 3 | 76.4-77 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 2 | 24,36 |  |
| rat_prop | high | obj:egg_2 | rat:blancher | egg_whole / blancher (spine_01) | depth 18 mm | 1 | 28 |  |
| rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (shinR) | depth 17 mm | 2 | 28,380 |  |
| poke:rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (shinR) | depth 17 mm | 2 | 27.4-28 |  |
| rat_prop | high | obj:wok_eggs | rat:porter_a | scrambled_egg / porter_a (spine_02) | depth 18 mm | 1 | 364 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 13 mm | 15 | 80.5-85,89.4-95.5 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (forearmR) | depth 18 mm | 1 | 112 |  |
| poke:prop_prop | high | kitchen | obj:egg_2 | kitchen_cabinets / egg_whole | depth 18 mm | 1 | 27.4 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (hips) | depth 17 mm | 2 | 16-20 |  |
| rat_rat | high | rat:chef | rat:chopper | chef / chopper (finger_4_02R/spine_02) | depth 16 mm | 7 | 352,384,392-396,452,496-500 |  |
| held_vs_holder | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01R) | depth 17 mm | 1 | 156 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (hips/thighL) | depth 17 mm | 3 | 12,464,560 |  |
| poke:rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (ear_01L) | depth 17 mm | 3 | 28-30.5 |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (tail_02) | depth 17 mm | 2 | 576-580 |  |
| rat_prop | high | obj:plate_egg | rat:scallion_cut | plate_egg / scallion_cut (thighR) | depth 17 mm | 1 | 348 |  |
| held_vs_holder | high | obj:oil_dish | rat:chef | oil_dish / chef (head) | depth 17 mm | 1 | 324 |  |
| rat_sunk | high | rat:porter_a | obj:bowl_3 |  | depth 17 mm | 1 | 372 |  |
| needle:obj_float | high | obj:plate_egg |  |  | gap 12 mm | 16 | 560-620 |  |
| held_vs_surface | high | obj:tomato_1 | obj:tomato_2 | tom_whole_skin / tom_whole_skin | depth 17 mm | 1 | 8 |  |
| poke:rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (ear_01R) | depth 16 mm | 3 | 28-30.5 |  |
| rat_prop | high | obj:carton | rat:blancher | carton / blancher (upper_armR) | depth 17 mm | 1 | 28 |  |
| rat_prop | high | obj:egg_1 | rat:blancher | egg_whole / blancher (head) | depth 17 mm | 1 | 28 |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (upper_armR) | depth 10 mm | 20 | 4,96,112,264,272,288,296,304,312,368,380… |  |
| rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (upper_armL) | depth 17 mm | 1 | 488 |  |
| needle:rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (forearmL) | depth 17 mm | 1 | 350 |  |
| rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (chest/shinR) | depth 17 mm | 1 | 28 |  |
| poke:rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (chest/shinR) | depth 17 mm | 1 | 28 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 12 mm | 16 | 140-200 |  |
| needle:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 32 | 350-410,560-620 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (thighL/toeR) | depth 16 mm | 3 | 376,584-588 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (footR) | depth 16 mm | 2 | 68,552 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 20 | 36,52-56,64-72,88,96-104,120-124,152-156… |  |
| poke:rat_prop | high | obj:egg_3 | rat:blancher | egg_whole / blancher (thighR) | depth 16 mm | 2 | 73.4-74 |  |
| rat_prop | high | obj:egg_4 | rat:porter_b | egg_whole / porter_b (spine_01) | depth 16 mm | 1 | 28 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 22 | 96,104-108,120-132,140-148,156,204-212,2… |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (shinR) | depth 15 mm | 4 | 312,336-344 |  |
| poke:rat_prop | high | obj:egg_1 | rat:blancher | egg_whole / blancher (head) | depth 16 mm | 1 | 28 |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (upper_armL) | depth 16 mm | 3 | 52,576,608 |  |
| poke:rat_sunk | high | rat:blancher | obj:egg_bowl |  / egg_bowl | depth 16 mm | 2 | 76.4-76.5 |  |
| rat_prop | high | prop:stand_blancher | rat:plater | stand_blancher_body / plater (ear_01R) | depth 15 mm | 3 | 480,540,548 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_peeling_skin / peeler_1 (forearmL) | depth 16 mm | 1 | 172 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:blancher | tasting_spoon / blancher (thighL) | depth 16 mm | 1 | 80.5 |  |
| rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (thighL) | depth 15 mm | 3 | 204-208,244 |  |
| poke:rat_prop | high | obj:egg_2 | rat:porter_b | egg_whole / porter_b (hips) | depth 16 mm | 2 | 27.4-28 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 30 | 100-124,132,140-172,184-212,224-240 |  |
| poke:rat_sunk | high | rat:blancher | obj:wok |  / prop_wok_merged_MAT_atlas_2 | depth 15 mm | 3 | 84.4-85 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (thighR) | depth 15 mm | 3 | 72,128,160 |  |
| needle:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (ear_01L) | depth 10 mm | 18 | 144,152-200,354,374-378,402 |  |
| needle:held_vs_surface | high | obj:spider | prop:prop_pepper | dyn_spider_merged_MAT_atlas_2 / prop_pepper_merged_MAT_atlas_2 | depth 11 mm | 15 | 144-200 |  |
| rat_sunk | high | rat:porter_b | prop:stand_blancher |  / stand_blancher_body | depth 16 mm | 1 | 12 |  |
| held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 16 mm | 1 | 76 |  |
| poke:rat_prop | high | obj:egg_4 | rat:porter_b | egg_whole / porter_b (spine_01) | depth 16 mm | 1 | 28 |  |
| rat_prop | high | prop:prop_garlic | rat:scallion_wash | prop_garlic_merged_FOOD_atlas_6 / scallion_wash (footR) | depth 15 mm | 1 | 604 |  |
| poke:rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (shoulderR) | depth 15 mm | 2 | 73.4-74 |  |
| poke:rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (spine_02/ear_01L) | depth 15 mm | 2 | 28,75.5 |  |
| rat_prop | high | obj:wok | rat:blancher | prop_wok_merged_MAT_atlas_2 / blancher (spine_01) | depth 15 mm | 1 | 84 |  |
| held_vs_surface | high | obj:bowl_1 | obj:pot | bowl_1 / prop_pot_merged_MAT_atlas_2 | depth 15 mm | 1 | 76 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_02) | depth 15 mm | 1 | 328 |  |
| rat_prop | high | obj:dish_whites | rat:taster | dish_whites / taster (upper_armL) | depth 15 mm | 1 | 380 |  |
| rat_prop | high | obj:egg_2 | rat:porter_b | egg_whole / porter_b (hips) | depth 15 mm | 1 | 28 |  |
| held_vs_surface | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_halved_1_1 | depth 15 mm | 1 | 296 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (forearmR) | depth 15 mm | 2 | 52,60 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_FOOD_atlas_6 / seasoner (head) | depth 15 mm | 1 | 184 |  |
| rat_rat | high | rat:plater | rat:seasoner | plater / seasoner (ear_01R/spine_01) | depth 15 mm | 1 | 508 |  |
| poke:rat_prop | high | obj:pot | rat:cracker_1 | prop_pot_merged_MAT_atlas_2 / cracker_1 (hips) | depth 14 mm | 2 | 73.4-74 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_14) | depth 13 mm | 7 | 4-16,24,32,40 |  |
| rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (hips) | depth 15 mm | 1 | 56 |  |
| poke:rat_prop | high | obj:oil_dish | rat:blancher | oil_dish / blancher (shinL) | depth 14 mm | 3 | 81.4-82 |  |
| poke:rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (finger_1_02R/hips) | depth 14 mm | 2 | 27.4-28 |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (tail_07/thighR) | depth 15 mm | 1 | 412 |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (head) | depth 14 mm | 4 | 316-320,388-392 |  |
| needle:rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (ear_01R/head) | depth 14 mm | 2 | 140,374 |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_wash | dish_whites / scallion_wash (forearmR) | depth 14 mm | 2 | 89.4-90 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (tail_01) | depth 13 mm | 4 | 8,16,280,312 |  |
| rat_sunk | high | rat:porter_a | obj:bowl_1 |  | depth 14 mm | 1 | 368 |  |
| rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (spine_02/ear_01L) | depth 14 mm | 1 | 28 |  |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (spine_02) | depth 14 mm | 2 | 288-292 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 14 mm | 2 | 85,91 |  |
| rat_prop | high | obj:colander | rat:plater | colander_body / plater (neck) | depth 14 mm | 1 | 420 |  |
| needle:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (shinR) | depth 9 mm | 16 | 140-200 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / spider_basket | depth 13 mm | 4 | 324,332,340-344 |  |
| needle:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (spine_01) | depth 9 mm | 15 | 144-200 |  |
| rat_prop | high | prop:prop_mug | rat:scallion_cut | prop_mug_merged_MAT_atlas_2 / scallion_cut (thighR) | depth 14 mm | 1 | 656 |  |
| rat_prop | high | obj:tomato_3 | rat:scorer | tom_quartered_3_1 / scorer (spine_02) | depth 13 mm | 2 | 284,292 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (hips) | depth 13 mm | 2 | 296-300 |  |
| held_vs_surface | high | obj:carton | obj:egg_3 | carton / egg_whole | depth 14 mm | 1 | 100 |  |
| rat_float | high | rat:porter_a | kitchen |  / kitchen_counter | gap 14 mm | 1 | 388 |  |
| rat_rat | high | rat:porter_a | rat:scallion_wash | porter_a / scallion_wash (head/head) | depth 13 mm | 3 | 440,496-500 |  |
| poke:rat_prop | high | obj:brush | rat:scorer | brush / scorer (thighR) | depth 14 mm | 1 | 27.4 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_a | prop_garlic_merged_FOOD_atlas_6 / porter_a (neck) | depth 14 mm | 1 | 600 |  |
| poke:held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 13 mm | 4 | 27.4-30.5 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (hips) | depth 13 mm | 2 | 76-80 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (thighR) | depth 8 mm | 16 | 350-410 |  |
| needle:rat_rat | high | rat:blancher | rat:plater | blancher / plater (shinL/tail_07) | depth 13 mm | 3 | 140,184,196 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (ear_01L) | depth 10 mm | 11 | 73.4,80.5-95.5 |  |
| needle:held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 8 mm | 16 | 140-200 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_b | egg_bowl / porter_b (head) | depth 13 mm | 2 | 300,308 |  |
| poke:prop_prop | high | kitchen | obj:egg_3 | kitchen_cabinets / egg_whole | depth 13 mm | 3 | 27.4-29.5 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 3 | 584-592 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 23 | 0-8,48-52,60,80-84,128,152,160,180,196,2… |  |
| rat_prop | high | obj:bowl_1 | rat:noodle_cook | bowl_1 / noodle_cook (spine_01) | depth 13 mm | 1 | 576 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (chest) | depth 13 mm | 1 | 416 |  |
| poke:held_vs_holder | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (head) | depth 11 mm | 8 | 81.4-87.5 |  |
| rat_sunk | high | rat:scallion_wash | obj:bowl_3 |  | depth 13 mm | 1 | 612 |  |
| needle:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_11) | depth 12 mm | 4 | 156,164,188-192 |  |
| poke:rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (head) | depth 10 mm | 10 | 27.4,73.4,79-82,89.4-94.5 |  |
| needle:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (tail_01) | depth 8 mm | 16 | 140-200 |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (head) | depth 11 mm | 7 | 164,184,252,296,668,676,692 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footL) | depth 10 mm | 10 | 424,432,444-448,456,484,492-496,516-520 |  |
| held_vs_surface | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 12 mm | 1 | 288 |  |
| rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (upper_armR/hips) | depth 12 mm | 1 | 612 |  |
| needle:prop_prop | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_blanched_skin | depth 8 mm | 15 | 144-200 |  |
| rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_01) | depth 12 mm | 1 | 80 |  |
| rat_float | high | rat:scallion_cut | kitchen |  / kitchen_counter | gap 12 mm | 1 | 312 |  |
| poke:rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (shinR) | depth 9 mm | 9 | 73.4-80.5 |  |
| needle:held_vs_surface | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 7 mm | 15 | 354-410 |  |
| held_vs_surface | high | obj:carton | obj:ice_bath | carton / prop_ice_bath_merged_MAT_atlas_2 | depth 12 mm | 1 | 36 |  |
| rat_prop | high | obj:scallions | rat:scallion_wash | scal_whole_leaves / scallion_wash (head) | depth 12 mm | 1 | 60 |  |
| needle:rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (tail_02) | depth 7 mm | 16 | 350-410 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_peeling_skin / peeler_1 (forearmL) | depth 12 mm | 1 | 212 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (thighR) | depth 12 mm | 1 | 268 |  |
| rat_prop | high | obj:tomato_2 | rat:cracker_1 | tom_scored_skin / cracker_1 (thighL) | depth 12 mm | 1 | 68 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_1 | cracker_1 / peeler_1 (spine_01/tail_03) | depth 12 mm | 1 | 196 |  |
| rat_prop | high | obj:tomato_3 | rat:chopper | tom_quartered_0_2 / chopper (head) | depth 12 mm | 1 | 312 |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (ear_01R) | depth 12 mm | 1 | 316 |  |
| rat_prop | high | prop:stand_chef | rat:seasoner | stand_chef_merged_MAT_atlas_2 / seasoner (head) | depth 12 mm | 1 | 416 |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (tail_01) | depth 11 mm | 3 | 336,424-428 |  |
| poke:rat_prop | high | obj:towel | rat:cracker_1 | towel / cracker_1 (forearmL) | depth 11 mm | 2 | 29.5-30.5 |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (shinL/tail_03) | depth 11 mm | 1 | 412 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 1 | 284 |  |
| poke:rat_prop | high | obj:egg_1 | rat:porter_b | egg_whole / porter_b (toeR) | depth 11 mm | 1 | 27.4 |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_counter / blancher (tail_12) | depth 9 mm | 7 | 29.5,83.5-93 |  |
| rat_prop | high | obj:wok_eggs | rat:chef | scrambled_egg / chef (spine_01) | depth 11 mm | 1 | 404 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (thighL/thighR) | depth 11 mm | 1 | 36 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (thighL) | depth 11 mm | 1 | 244 |  |
| poke:held_vs_surface | high | obj:carton | obj:egg_2 | carton / egg_whole | depth 11 mm | 1 | 74 |  |
| held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 11 mm | 1 | 76 |  |
| rat_prop | high | obj:plate_egg | rat:porter_a | plate_egg / porter_a (spine_02) | depth 11 mm | 1 | 364 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (thighL/tail_03) | depth 11 mm | 1 | 380 |  |
| poke:rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (tail_05) | depth 11 mm | 1 | 30.5 |  |
| rat_prop | high | obj:wok | rat:plater | prop_wok_merged_MAT_atlas_2 / plater (footL) | depth 10 mm | 2 | 500,516 |  |
| prop_prop | high | obj:noodles | prop:prop_dish_rack | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_dish_rack_merged_MAT_atlas_2 | depth 10 mm | 2 | 388-392 |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (neck) | depth 10 mm | 2 | 81.5-82 |  |
| rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (thighL/thighL) | depth 11 mm | 1 | 600 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (shinR) | depth 10 mm | 2 | 352-356 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (thighR) | depth 9 mm | 7 | 316,332-352 |  |
| poke:rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 11 mm | 1 | 90.4 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (shoulderR) | depth 9 mm | 4 | 288-292,300,596 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 9 mm | 4 | 380,400-404,412 |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 10 mm | 1 | 28 |  |
| held_vs_surface | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_FOOD_atlas_6 | depth 10 mm | 1 | 168 |  |
| poke:rat_prop | high | obj:spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 8 mm | 8 | 29.5,73.4,83.5,89.4-92 |  |
| poke:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 14 | 29.5-30.5,75.5-79.5,84.4-84.5,93-95.5 |  |
| rat_prop | high | prop:prop_mug | rat:scorer | prop_mug_merged_MAT_atlas_2 / scorer (hips) | depth 10 mm | 1 | 44 |  |
| rat_prop | high | misc:letterboard | rat:porter_a | ? / porter_a (thighR) | depth 10 mm | 1 | 576 |  |
| rat_prop | high | obj:bowl_1 | rat:scorer | bowl_1 / scorer (head) | depth 10 mm | 1 | 604 |  |
| needle:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 16 | 560-620 |  |
| held_vs_holder | high | obj:scallions | rat:scallion_wash | scal_whole_leaves / scallion_wash (head) | depth 10 mm | 1 | 44 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (head/finger_4_02R) | depth 10 mm | 2 | 8,312 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (footR) | depth 9 mm | 2 | 424,548 |  |
| rat_prop | high | obj:egg_3 | rat:porter_a | egg_whole / porter_a (ear_01R) | depth 10 mm | 1 | 24 |  |
| rat_prop | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (hips) | depth 10 mm | 1 | 44 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 10 mm | 1 | 248 |  |
| held_vs_holder | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (head) | depth 10 mm | 1 | 316 |  |
| needle:rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (tail_01) | depth 10 mm | 1 | 350 |  |
| needle:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (upper_armL) | depth 8 mm | 6 | 140,180-184,370,394,402 |  |
| rat_prop | high | prop:stand_porters_group | rat:plater | stand_porter_a_merged_MAT_atlas_2 / plater (footR) | depth 10 mm | 1 | 412 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_11) | depth 10 mm | 1 | 36 |  |
| rat_prop | high | prop:prop_bowls | rat:porter_b | prop_bowls_merged_MAT_atlas_2 / porter_b (chest) | depth 9 mm | 1 | 24 |  |
| poke:rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (spine_01/tail_05) | depth 9 mm | 1 | 74 |  |
| rat_prop | high | misc:posters | rat:porter_a | ? / porter_a (ear_01R) | depth 9 mm | 3 | 276,288,296 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 8 mm | 6 | 0-20 |  |
| rat_prop | high | obj:egg_4 | rat:porter_a | egg_whole / porter_a (ear_01L) | depth 9 mm | 1 | 24 |  |
| rat_prop | high | prop:stand_reader | rat:scallion_cut | stand_reader_merged_MAT_atlas_2 / scallion_cut (tail_02) | depth 9 mm | 1 | 484 |  |
| held_vs_holder | high | obj:ladle | rat:plater | dyn_ladle_merged_MAT_atlas_2 / plater (head) | depth 7 mm | 6 | 500,508,524-532,540 |  |
| poke:rat_prop | high | prop:stand_chef | rat:blancher | stand_chef_merged_MAT_atlas_2 / blancher (spine_01) | depth 8 mm | 3 | 81.4-82 |  |
| rat_prop | high | obj:ice_bath | rat:porter_a | prop_ice_bath_merged_MAT_atlas_2 / porter_a (hips) | depth 9 mm | 1 | 36 |  |
| poke:rat_prop | high | obj:compost | rat:cracker_2 | compost_bowl / cracker_2 (ear_01R) | depth 9 mm | 1 | 94.5 |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (footL) | depth 7 mm | 6 | 36,48,288,304-308,640 |  |
| rat_prop | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (head) | depth 8 mm | 3 | 348,448,528 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 6 | 0-20 |  |
| rat_rat | high | rat:peeler_1 | rat:scallion_cut | peeler_1 / scallion_cut (thighR/thighL) | depth 9 mm | 2 | 312,608 |  |
| rat_prop | high | obj:compost | rat:cracker_2 | compost_bowl / cracker_2 (ear_01R) | depth 9 mm | 1 | 148 |  |
| rat_prop | high | obj:tasting_spoon | rat:porter_a | tasting_spoon / porter_a (thighR) | depth 9 mm | 1 | 364 |  |
| poke:rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (upper_armL) | depth 9 mm | 1 | 29.5 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 8 mm | 2 | 78.4-78.5 |  |
| rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (shinR) | depth 9 mm | 1 | 16 |  |
| held_vs_surface | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 9 mm | 1 | 596 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (upper_armR) | depth 9 mm | 1 | 600 |  |
| poke:rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (forearmR) | depth 9 mm | 1 | 74 |  |
| poke:rat_prop | high | obj:plating_spider | rat:cracker_1 | dyn_spider_merged_MAT_atlas_2 / cracker_1 (spine_02) | depth 9 mm | 1 | 73.4 |  |
| poke:rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 9 mm | 1 | 74 |  |
| needle:rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (tail_14) | depth 8 mm | 3 | 144-148,172 |  |
| prop_prop | high | kitchen | obj:egg_3 | kitchen_counter / egg_whole | depth 9 mm | 1 | 28 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (tail_03) | depth 9 mm | 1 | 68 |  |
| rat_rat | high | rat:blancher | rat:seasoner | blancher / seasoner (tail_07/finger_1_02R) | depth 8 mm | 3 | 188,608,636 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 8 mm | 1 | 280 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 6 | 0-20 |  |
| held_vs_holder | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 8 mm | 3 | 344,432-436 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (upper_armL) | depth 8 mm | 1 | 86.5 |  |
| rat_prop | high | kitchen | rat:chef | kitchen_cabinets / chef (shoulderR) | depth 8 mm | 1 | 432 |  |
| held_vs_holder | high | obj:wok_spoon | rat:taster | spoon / taster (forearmR) | depth 8 mm | 1 | 416 |  |
| rat_prop | high | obj:pot | rat:plater | prop_pot_merged_MAT_atlas_2 / plater (shinR) | depth 8 mm | 1 | 452 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (hips) | depth 8 mm | 1 | 576 |  |
| needle:rat_rat | high | rat:chef | rat:plater | chef / plater (upper_armR/head) | depth 8 mm | 1 | 560 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 6 mm | 6 | 348,412,420,524,532,540 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 8 mm | 1 | 24 |  |
| held_vs_surface | high | obj:carton | obj:pot | carton / prop_pot_merged_MAT_atlas_2 | depth 8 mm | 1 | 380 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_25 / peeler_1 (head) | depth 8 mm | 1 | 248 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (tail_01/thighR) | depth 8 mm | 1 | 352 |  |
| rat_prop | high | prop:prop_board | rat:peeler_1 | prop_board_merged_MAT_atlas_2 / peeler_1 (toeR) | depth 8 mm | 1 | 576 |  |
| rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (tail_05/thighR) | depth 8 mm | 1 | 272 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (footL) | depth 8 mm | 1 | 87.5 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (upper_armL) | depth 5 mm | 8 | 248,440,448,464,472,496,504,540 |  |
| poke:prop_prop | high | kitchen | obj:egg_1 | kitchen_counter / egg_whole | depth 7 mm | 2 | 27.4-29.5 |  |
| rat_prop | high | prop:prop_pepper | rat:plater | prop_pepper_merged_MAT_atlas_2 / plater (tail_13) | depth 7 mm | 1 | 552 |  |
| rat_rat | high | rat:chef | rat:plater | chef / plater (upper_armR/head) | depth 7 mm | 1 | 560 |  |
| poke:rat_prop | high | obj:towel | rat:scallion_wash | towel / scallion_wash (forearmL) | depth 7 mm | 1 | 74 |  |
| poke:rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (footL) | depth 7 mm | 1 | 87.5 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_25 / peeler_1 (head) | depth 7 mm | 1 | 248 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:cracker_1 | tom_scored_skin / cracker_1 (upper_armL) | depth 7 mm | 1 | 93 |  |
| held_vs_holder | high | obj:plating_spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 7 mm | 2 | 440,448 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 7 mm | 1 | 72 |  |
| held_vs_holder | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (upper_armR) | depth 7 mm | 2 | 84-88 |  |
| rat_prop | high | misc:letterboard | rat:noodle_cook | ? / noodle_cook (thighL) | depth 7 mm | 1 | 72 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_25 / peeler_2 (head) | depth 7 mm | 1 | 176 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 1 | 216 |  |
| rat_prop | high | misc:posters | rat:plater | ? / plater (ear_01R) | depth 7 mm | 1 | 512 |  |
| rat_rat | high | rat:blancher | rat:scallion_cut | blancher / scallion_cut (tail_14/head) | depth 7 mm | 1 | 604 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_quartered_1_1 | depth 6 mm | 3 | 308-316 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_a | cracker_1 / porter_a (upper_armR/neck) | depth 7 mm | 1 | 364 |  |
| rat_prop | high | prop:prop_garlic | rat:chopper | prop_garlic_merged_FOOD_atlas_6 / chopper (thighL) | depth 7 mm | 1 | 40 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_FOOD_atlas_16 / porter_b (tail_11) | depth 7 mm | 1 | 384 |  |
| rat_prop | high | obj:towel | rat:plater | towel / plater (tail_05) | depth 7 mm | 1 | 412 |  |
| rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_b_merged_MAT_atlas_2 / noodle_cook (head) | depth 6 mm | 1 | 40 |  |
| rat_prop | high | obj:carton | rat:cracker_1 | carton / cracker_1 (upper_armR) | depth 6 mm | 1 | 100 |  |
| needle:rat_prop | high | obj:sponge | rat:scallion_wash | dyn_sponge_merged_MAT_atlas_2 / scallion_wash (upper_armR) | depth 6 mm | 2 | 144,354 |  |
| rat_prop | high | prop:prop_letterboard | rat:porter_a | prop_letterboard_merged_MAT_atlas_2 / porter_a (ear_01L) | depth 6 mm | 1 | 576 |  |
| poke:rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_13) | depth 6 mm | 2 | 29.5-30.5 |  |
| rat_prop | high | prop:prop_cookbooks | rat:porter_b | prop_cookbooks_merged_MAT_atlas_2 / porter_b (footR) | depth 6 mm | 1 | 24 |  |
| held_vs_surface | high | misc:posters | obj:ladle | ? / dyn_ladle_merged_MAT_atlas_2 | depth 6 mm | 1 | 508 |  |
| poke:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 4 | 27.4-30.5 |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter / peeler_1 (footL) | depth 6 mm | 2 | 252,452 |  |
| rat_prop | high | obj:egg_3 | rat:scorer | egg_cracked / scorer (tail_08) | depth 6 mm | 2 | 288-292 |  |
| rat_prop | high | obj:pot | rat:cracker_1 | prop_pot_merged_MAT_atlas_2 / cracker_1 (thighL) | depth 6 mm | 1 | 72 |  |
| rat_rat | high | rat:chopper | rat:peeler_2 | chopper / peeler_2 (tail_11/footL) | depth 6 mm | 1 | 280 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (spine_02) | depth 6 mm | 1 | 340 |  |
| rat_prop | high | misc:letterboard | rat:porter_b | ? / porter_b (thighR) | depth 6 mm | 1 | 372 |  |
| rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (tail_10) | depth 6 mm | 1 | 36 |  |
| rat_prop | high | obj:dish_greens | rat:porter_a | dish_greens / porter_a (tail_07) | depth 6 mm | 1 | 384 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (thighL) | depth 6 mm | 1 | 96 |  |
| poke:held_vs_surface | high | kitchen | obj:carton | kitchen_cabinets / carton | depth 6 mm | 1 | 27.4 |  |
| held_vs_surface | high | obj:egg_bowl | obj:wok | egg_bowl / prop_wok_merged_MAT_atlas_2 | depth 6 mm | 1 | 332 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 4 | 300-312 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (tail_08) | depth 5 mm | 1 | 0 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 1 | 248 |  |
| prop_prop | high | obj:carton | obj:tomato_1 | carton / tom_halved_0_2 | depth 5 mm | 1 | 304 |  |
| prop_prop | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 1 | 320 |  |
| rat_prop | high | obj:compost | rat:porter_b | compost_bowl / porter_b (tail_14) | depth 5 mm | 1 | 376 |  |
| held_vs_surface | high | kitchen | obj:ladle | kitchen_cabinets / dyn_ladle_merged_MAT_atlas_2 | depth 5 mm | 1 | 512 |  |
| poke:rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (head) | depth 5 mm | 1 | 75.5 |  |
| poke:held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 1 | 80.5 |  |
| rat_prop | high | obj:egg_4 | rat:taster | egg_whole / taster (thighR) | depth 5 mm | 1 | 36 |  |
| held_vs_surface | high | obj:scallions | prop:stand_porters_group | scal_whole_leaves / stand_porter_a_merged_MAT_atlas_2 | depth 5 mm | 1 | 44 |  |
| rat_prop | high | obj:plating_spider | rat:cracker_1 | dyn_spider_merged_MAT_atlas_2 / cracker_1 (spine_02) | depth 5 mm | 1 | 72 |  |
| rat_prop | high | prop:stand_chef | rat:scallion_cut | stand_chef_merged_MAT_atlas_2 / scallion_cut (forearmR) | depth 5 mm | 1 | 380 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 4 mm | 2 | 80,364 |  |
| rat_rat | high | rat:blancher | rat:plater | blancher / plater (spine_01/tail_05) | depth 4 mm | 2 | 140,220 |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged_MAT_atlas_2 / porter_a (toeR) | depth 4 mm | 2 | 376,604 |  |
| prop_prop | high | obj:plating_spider | prop:prop_dish_rack | dyn_spider_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 1 | 56 |  |
| rat_prop | high | obj:wok_spoon | rat:seasoner | spoon / seasoner (tail_01) | depth 5 mm | 1 | 552 |  |
| rat_prop | high | obj:salt | rat:seasoner | prop_salt_merged_FOOD_atlas_6 / seasoner (head) | depth 5 mm | 1 | 172 |  |
| held_vs_surface | high | obj:egg_bowl | prop:stand_chef | egg_bowl / stand_chef_merged_MAT_atlas_2 | depth 5 mm | 1 | 336 |  |
| rat_rat | high | rat:chopper | rat:taster | chopper / taster (tail_14/spine_01) | depth 5 mm | 1 | 380 |  |
| rat_rat | high | rat:blancher | rat:peeler_1 | blancher / peeler_1 (thighL/thighL) | depth 5 mm | 1 | 608 |  |
| rat_prop | high | prop:stand_chef | rat:chef | stand_chef_merged_MAT_atlas_2 / chef (tail_05) | depth 4 mm | 2 | 404,412 |  |
| poke:held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 4 mm | 2 | 29.5-30.5 |  |
| held_vs_surface | high | obj:pot | prop:prop_fruit_bowl | prop_pot_merged_MAT_atlas_2 / prop_fruit_bowl_merged_MAT_atlas_2 | depth 4 mm | 1 | 60 |  |
| held_vs_surface | high | obj:ladle | prop:stand_ladle | dyn_ladle_merged_MAT_atlas_2 / stand_ladle_body | depth 4 mm | 1 | 500 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_a_merged_MAT_atlas_2 / noodle_cook (upper_armR) | depth 4 mm | 1 | 30.5 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 4 mm | 1 | 32 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:noodle_cook | prop_fruit_bowl_merged_MAT_atlas_2 / noodle_cook (tail_07) | depth 4 mm | 1 | 64 |  |
| rat_prop | high | prop:prop_letterboard | rat:noodle_cook | prop_letterboard_merged_MAT_atlas_2 / noodle_cook (thighL) | depth 4 mm | 1 | 72 |  |
| rat_prop | high | obj:spider | rat:porter_a | dyn_spider_merged_MAT_atlas_2 / porter_a (tail_02) | depth 4 mm | 1 | 28 |  |
| rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (tail_03/tail_01) | depth 4 mm | 1 | 148 |  |
| rat_prop | high | prop:prop_crock | rat:scorer | prop_crock_merged_MAT_atlas_2 / scorer (tail_07) | depth 4 mm | 1 | 308 |  |
| poke:rat_prop | high | obj:spider | rat:porter_a | dyn_spider_merged_MAT_atlas_2 / porter_a (tail_02) | depth 4 mm | 1 | 28 |  |
| poke:rat_rat | high | rat:blancher | rat:plater | blancher / plater (head/tail_05) | depth 4 mm | 1 | 29.5 |  |
| poke:rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (head) | depth 4 mm | 1 | 92.4 |  |
| needle:rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (tail_04/tail_13) | depth 4 mm | 1 | 580 |  |
| needle:rat_prop | high | obj:wok_spoon | rat:seasoner | spoon / seasoner (tail_04) | depth 4 mm | 1 | 588 |  |
| needle:rat_rat | high | rat:plater | rat:taster | plater / taster (upper_armL/upper_armR) | depth 4 mm | 1 | 592 |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 4 mm | 1 | 332 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (tail_01) | depth 4 mm | 1 | 348 |  |
| rat_stacked | high | rat:blancher | rat:porter_b |  | dist 0.0327 m | 1 | 28 |  |
| poke:rat_stacked | high | rat:blancher | rat:porter_b |  | dist 0.0327 m | 1 | 28 |  |
| rat_overlap | high | rat:porter_a | rat:porter_b |  | dist 0.0181 m | 1 | 348 |  |
| rat_overlap | high | rat:cracker_1 | rat:plater |  | dist 0.0286 m | 1 | 460 |  |
| poke:rat_overlap | high | rat:cracker_2 | rat:blancher |  | dist 0.0264 m | 1 | 73.4 |  |

## Allowlisted
- prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (95)
- prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (117)
- prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (110)
- needle:prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (48)
- prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (95)
- prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (95)
- prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (32)
- prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (32)
- needle:prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (32)
- needle:prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (110)
- prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (124)
- prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (117)
- needle:prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (48)
- needle:prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (48)
- prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- needle:prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- held_vs_holder obj:bowl_1 / rat:scallion_wash: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (110)
- needle:prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (112)
- prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (85)
- held_vs_holder obj:dish_whites / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:tomato_1 / rat:scorer: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:dish_greens / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:rat_prop obj:tomato_1 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:held_vs_surface obj:egg_2 / obj:pot: §gate (b): authored hand/tool contact only: food in its vessel (1)
- needle:prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- needle:prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- held_vs_holder obj:carton / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- poke:held_vs_surface obj:dish_greens / obj:scallions: §gate (b): authored hand/tool contact only: food in its vessel (1)
- poke:held_vs_surface obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (4)
- needle:prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (32)
- held_vs_surface obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- rat_prop obj:tomato_2 / rat:chopper: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:bowl_1 / rat:noodle_cook: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_4 / obj:ice_bath: §gate (b): authored hand/tool contact only: food in its vessel (1)
- prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (14)
- held_vs_surface obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_surface obj:plate_egg / obj:tasting_spoon: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- held_vs_surface obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- needle:prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (16)
- held_vs_holder obj:bowl_3 / rat:porter_b: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- poke:prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (4)
- poke:prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (11)
- held_vs_surface obj:pot / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_holder obj:egg_3 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:spider / rat:blancher: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (3)
- poke:held_vs_holder obj:scallion_knife / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- held_vs_surface obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (2)
- prop_prop obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- rat_prop obj:recipe_card / rat:chopper: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_surface obj:dish_greens / obj:scallions: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_surface obj:pot / obj:spider: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- prop_prop kitchen / obj:egg_1: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (27)
- prop_prop kitchen / obj:egg_2: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (27)
- prop_prop kitchen / obj:egg_3: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (27)
- prop_prop kitchen / obj:egg_4: §gate (b): food waste inside the kitchen compost bin (food in its vessel; director 2026-12-15) (27)
