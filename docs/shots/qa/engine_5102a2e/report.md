# QA audit: engine_5102a2e

- commit: `5102a2e HEAD`, quality=low, every 2 s over 0-720 s, cams default,counter; runtime 1253 s
- **FAIL**: 717 open issue groups (rat_prop 238, prop_prop 88, rat_rat 91, obj_float 4, needle:rat_prop 22, needle:prop_prop 35, rat_sunk 14, rat_float 23, held_vs_surface 76, held_vs_holder 47, needle:rat_rat 7, obj_no_support 6, needle:obj_no_support 1, no_support 6, rat_stacked 1, static_prop_prop 1, rat_overlap 9, long_idle 23, zfight_hint 2, visible_template 23); 0 allowlisted
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=324, 31 samples through the break (issues tagged scenario); pokes skipped: no director.poke(id) API on this branch
- budget (§25a, default quality = low, 1280x800, default cam): **34.28 MB** transferred (uncompressed local server; limit 5), **333** draw calls (150), **138** programs (30), **1624353** triangles (300k) → FAIL: transfer 34.28 MB > 5; draw calls 333 > 150; programs 138 > 30; triangles 1624353 > 300k
  - load: [load] ms since kitchen start {"kitchen":481,"environment":597,"sky+rain+reflection":1130,"posters":1538,"props":2144,"compileRoom":2271,"firstRoomFrame":12067,"rats":27170,"fx":27188,"dance":27318,"compileCast":27465,"firstFrames":78299}
  - biggest: rat_anims.glb 6.61, kitchen.glb 6.39, skyline.glb 5.66, props.glb 3.97, rat_dances.glb 1.95, kitchen_window_reflection.hdr 1.59, kitchen_probe.hdr 1.54, cdgs.png 1.5
- contact sheets: [default 0-152](sheet_default_01.jpg) · [default 160-312](sheet_default_02.jpg) · [default 320-472](sheet_default_03.jpg) · [default 480-632](sheet_default_04.jpg) · [default 640-712](sheet_default_05.jpg) · [counter 0-152](sheet_counter_01.jpg) · [counter 160-312](sheet_counter_02.jpg) · [counter 320-472](sheet_counter_03.jpg) · [counter 480-632](sheet_counter_04.jpg) · [counter 640-712](sheet_counter_05.jpg)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| rat_prop | high | kitchen | rat:seasoner | kitchen_counter_2 / seasoner (tail_14) | depth 44 mm | 122 | 0-190,194,200,204,210,214-222,454,464-46… | [img](issues/01_rat_prop_kitchen_rat-seasoner.jpg) |
| rat_prop | high | kitchen | rat:whisker | kitchen_counter_2 / whisker (tail_14) | depth 44 mm | 143 | 0-186,214-222,380,390,400,412-414,418-45… | [img](issues/02_rat_prop_kitchen_rat-whisker.jpg) |
| rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (head) | depth 50 mm | 191 | 0-340,454,460-492,550,588 | [img](issues/03_rat_prop_obj-bowl_2_rat-plater.jpg) |
| prop_prop | high | obj:bowl_2 | prop:prop_bowls | bowl_2 / prop_bowls_merged | depth 50 mm | 231 | 0-340,600-718 | [img](issues/04_prop_prop_obj-bowl_2_prop-prop_bowls.jpg) |
| prop_prop | high | kitchen | obj:bowl_3 | kitchen_room_8 / bowl_3 | depth 40 mm | 231 | 0-344,604-718 | [img](issues/05_prop_prop_kitchen_obj-bowl_3.jpg) |
| prop_prop | high | kitchen | obj:sponge | kitchen_counter_2 / dyn_sponge_merged | depth 42 mm | 360 | 0-718 | [img](issues/06_prop_prop_kitchen_obj-sponge.jpg) |
| rat_prop | high | kitchen | rat:porter_a | kitchen_room_8 / porter_a (spine_01) | depth 50 mm | 181 | 8-14,20,30-44,48-56,60-68,74-324,328-330… | [img](issues/07_rat_prop_kitchen_rat-porter_a.jpg) |
| rat_prop | high | misc:arm_rest_frame__black | rat:porter_b | record_player__walnut_sides / porter_b (tail_01) | depth 50 mm | 125 | 86-334 | [img](issues/08_rat_prop_misc-arm_rest_frame__black_rat-porter_b.jpg) |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter_2 / chopper (tail_10) | depth 42 mm | 73 | 112-114,118-120,124-128,132-142,148-200,… | [img](issues/09_rat_prop_kitchen_rat-chopper.jpg) |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter_2 / peeler_1 (tail_14) | depth 43 mm | 70 | 132-146,152-154,204-214,220-238,242,250-… | [img](issues/10_rat_prop_kitchen_rat-peeler_1.jpg) |
| rat_prop | high | kitchen | rat:plater | kitchen_counter_2 / plater (tail_13) | depth 44 mm | 104 | 430-432,450,454-460,466,470-476,480-486,… | [img](issues/11_rat_prop_kitchen_rat-plater.jpg) |
| prop_prop | high | obj:bowl_1 | obj:pot | bowl_1 / prop_pot_merged | depth 49 mm | 75 | 570-718 | [img](issues/12_prop_prop_obj-bowl_1_obj-pot.jpg) |
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets_4 / blancher (head) | depth 32 mm | 91 | 0,164-166,174-176,192-194,200-202,210-21… | [img](issues/13_rat_prop_kitchen_rat-blancher.jpg) |
| rat_prop | high | kitchen | rat:scorer | kitchen_cabinets_4 / scorer (thighL) | depth 32 mm | 72 | 112-114,118-120,124-126,132-134,138-144,… | [img](issues/14_rat_prop_kitchen_rat-scorer.jpg) |
| rat_rat | high | rat:blancher | rat:taster | blancher / taster (hips/ear_01L) | depth 29 mm | 168 | 2-158,198-202,236-240,274-278,288-366,37… | [img](issues/15_rat_rat_rat-blancher_rat-taster.jpg) |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (spine_01/head) | depth 29 mm | 49 | 62-66,628-718 | [img](issues/16_rat_rat_rat-porter_a_rat-porter_b.jpg) |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (hips) | depth 29 mm | 97 | 234-326,620-718 | [img](issues/17_rat_prop_obj-compost_rat-chopper.jpg) |
| rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (spine_01/head) | depth 28 mm | 93 | 4-128,160-200,264,270,302,558-568 | [img](issues/18_rat_rat_rat-peeler_1_rat-peeler_2.jpg) |
| obj_float | high | obj:plating_spider |  |  | gap 71 mm | 33 | 376-440 | [img](issues/19_obj_float_obj-plating_spider_.jpg) |
| needle:rat_prop | high | kitchen | rat:noodle_cook | kitchen_room_8 / noodle_cook (tail_10) | depth 50 mm | 31 | 324-384 | [img](issues/20_needle:rat_prop_kitchen_rat-noodle_cook.jpg) |
| needle:rat_prop | high | misc:arm_rest_frame__black | rat:porter_b | record_player__walnut_sides / porter_b (finger_1_02R) | depth 50 mm | 31 | 324-384 | [img](issues/21_needle:rat_prop_misc-arm_rest_frame__black_rat-porter_b.jpg) |
| needle:prop_prop | high | obj:bowl_2 | prop:prop_bowls | bowl_2 / prop_bowls_merged | depth 50 mm | 31 | 324-384 | [img](issues/22_needle:prop_prop_obj-bowl_2_prop-prop_bowls.jpg) |
| needle:prop_prop | high | kitchen | obj:bowl_3 | kitchen_room_8 / bowl_3 | depth 40 mm | 31 | 324-384 | [img](issues/23_needle:prop_prop_kitchen_obj-bowl_3.jpg) |
| needle:prop_prop | high | kitchen | obj:sponge | kitchen_counter_2 / dyn_sponge_merged | depth 42 mm | 31 | 324-384 | [img](issues/24_needle:prop_prop_kitchen_obj-sponge.jpg) |
| rat_rat | high | rat:seasoner | rat:taster | seasoner / taster (head/spine_01) | depth 27 mm | 133 | 224-276,280-366,464,598-718 | [img](issues/25_rat_rat_rat-seasoner_rat-taster.jpg) |
| rat_rat | high | rat:cracker_1 | rat:whisker | cracker_1 / whisker (hips/thighR) | depth 27 mm | 187 | 0-78,118,168-170,186-212,224-370,608-718 | [img](issues/26_rat_rat_rat-cracker_1_rat-whisker.jpg) |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_counter_2 / noodle_cook (tail_07) | depth 27 mm | 239 | 0-324,330,334,570-594,598-718 | [img](issues/27_rat_prop_kitchen_rat-noodle_cook.jpg) |
| rat_prop | high | kitchen | rat:taster | kitchen_counter_2 / taster (tail_11) | depth 44 mm | 26 | 366,370,458,468-486,570-594 | [img](issues/28_rat_prop_kitchen_rat-taster.jpg) |
| needle:rat_prop | high | kitchen | rat:plater | kitchen_room_8 / plater (tail_14) | depth 50 mm | 26 | 326,330-348,352-378,382 | [img](issues/29_needle:rat_prop_kitchen_rat-plater.jpg) |
| rat_sunk | high | rat:scorer | obj:tomato_2 |  / tom_scored_skin | depth 44 mm | 25 | 152-200 | [img](issues/30_rat_sunk_rat-scorer_obj-tomato_2.jpg) |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter_2 / peeler_2 (tail_08) | depth 28 mm | 39 | 132-142,150-152,158,224-226,230-234,242,… |  |
| rat_prop | high | obj:oil_dish | rat:seasoner | oil_dish / seasoner (tail_08) | depth 24 mm | 62 | 458,598-718 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_quartered_1_1 / tom_whole_skin | depth 24 mm | 216 | 0-84,374-718 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_3 | tom_quartered_0_2 / tom_whole_skin | depth 24 mm | 173 | 374-718 |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets_13 / porter_b (hips) | depth 23 mm | 174 | 8-14,20,26-28,34-38,42-44,48-66,84,88-90… |  |
| rat_rat | high | rat:blancher | rat:whisker | blancher / whisker (head/spine_01) | depth 25 mm | 45 | 374-378,382,400-410,416-452,456-464,486,… |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 23 mm | 223 | 0-88,350-358,374-718 |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (tail_01) | depth 23 mm | 62 | 380,598-718 |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets_21 | gap 167 mm | 18 | 180-188,218-226,256-264,588,594-596 |  |
| prop_prop | high | kitchen | obj:tomato_2 | kitchen_cabinets_4 / tom_blanched_skin | depth 22 mm | 175 | 224,238,374-718 |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets_4 / tom_blanched_skin | depth 22 mm | 175 | 262,276,374-718 |  |
| needle:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets_4 / seasoner (tail_08) | depth 31 mm | 22 | 326-338,342-348,356-370,378-382 |  |
| rat_prop | high | obj:bowl_1 | rat:blancher | bowl_1 / blancher (upper_armR) | depth 50 mm | 16 | 168-172,176-178,206-210,214-216,244-248,… |  |
| prop_prop | high | obj:egg_1 | obj:egg_3 | egg_whole / egg_whole | depth 22 mm | 267 | 0-82,158-606 |  |
| prop_prop | high | obj:egg_2 | obj:egg_4 | egg_whole / egg_whole | depth 22 mm | 267 | 0-108,184-606 |  |
| rat_prop | high | obj:recipe_card | rat:reader | recipe_card / reader (spine_02) | depth 22 mm | 340 | 0-556,598-718 |  |
| prop_prop | high | obj:egg_2 | obj:skins_1 | egg_whole / dyn_tomato_skin_merged | depth 22 mm | 149 | 308-604 |  |
| rat_float | high | rat:porter_b | kitchen |  / kitchen_counter_7 | gap 370 mm | 14 | 6,16,32,48,54-56,62-66,78,82,338,378,420 |  |
| rat_prop | high | kitchen | rat:reader | kitchen_counter_2 / reader (tail_11) | depth 43 mm | 14 | 560,570-594 |  |
| rat_rat | high | rat:cracker_2 | rat:whisker | cracker_2 / whisker (head/spine_01) | depth 29 mm | 24 | 92,142-144,188-224,368-370 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (head/spine_02) | depth 21 mm | 190 | 96,122,126,148,152,174,186,190-554 |  |
| rat_float | high | rat:porter_a | kitchen |  / kitchen_room_8 | gap 261 mm | 12 | 22,28,58-66,378,388,392,416,618 |  |
| prop_prop | high | obj:egg_1 | obj:egg_4 | egg_whole / egg_whole | depth 21 mm | 254 | 0-82,184-606 |  |
| rat_prop | high | kitchen | rat:sweeper | kitchen_counter_2 / sweeper (tail_13) | depth 44 mm | 11 | 570-580,590,594-600 |  |
| rat_float | high | rat:taster | kitchen |  / kitchen_counter_2 | gap 101 mm | 10 | 384-386,400-412,436 |  |
| prop_prop | high | obj:egg_2 | obj:skins_2 | egg_whole / dyn_tomato_skin_merged | depth 20 mm | 149 | 308-604 |  |
| rat_float | high | rat:taster | obj:dish_whites |  | gap 66 mm | 8 | 438-452 |  |
| rat_prop | high | obj:bowl_3 | rat:whisker | bowl_3 / whisker (tail_01) | depth 44 mm | 8 | 556-568,604 |  |
| rat_rat | high | rat:blancher | rat:seasoner | blancher / seasoner (spine_01/ear_01R) | depth 19 mm | 91 | 0,236-238,274-278,288-456 |  |
| prop_prop | high | kitchen | obj:towel | kitchen_counter_2 / towel | depth 19 mm | 360 | 0-718 |  |
| prop_prop | high | kitchen | obj:scallions | kitchen_counter_2 / scal_whole_leaves_wilted | depth 42 mm | 7 | 80,84-94 |  |
| rat_prop | high | obj:bowl_2 | rat:taster | bowl_2 / taster (ear_01L) | depth 50 mm | 7 | 558-568,586 |  |
| rat_prop | high | prop:prop_board | rat:sweeper | prop_board_merged / sweeper (tail_06) | depth 19 mm | 52 | 586-588,592,602,624-718 |  |
| held_vs_surface | high | kitchen | obj:wok_spoon | kitchen_counter_2 / spoon | depth 41 mm | 6 | 398,472,476-482 |  |
| rat_float | high | rat:plater | kitchen |  / fridge_interior_1 | gap 125 mm | 5 | 436,500,508,542-544 |  |
| rat_prop | high | obj:bowl_1 | rat:chef | bowl_1 / chef (spine_01) | depth 45 mm | 5 | 560-568 |  |
| held_vs_surface | high | kitchen | obj:bowl_3 | kitchen_cabinets_4 / bowl_3 | depth 42 mm | 5 | 586,592,598-602 |  |
| rat_prop | high | obj:oil_dish | rat:whisker | oil_dish / whisker (handR) | depth 24 mm | 34 | 382-390,398-410,416-452,464,486,592 |  |
| held_vs_surface | high | kitchen | obj:tomato_3 | kitchen_cabinets_4 / tom_scored_skin | depth 33 mm | 6 | 94,220-224,288,298 |  |
| rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter_8 | gap 375 mm | 4 | 84,88-92 |  |
| rat_float | high | rat:chopper | kitchen |  / kitchen_counter_2 | gap 94 mm | 4 | 206,230,594,598 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (forearmL) | depth 50 mm | 4 | 588-590,594,598 |  |
| needle:rat_prop | high | kitchen | rat:porter_a | kitchen_room_8 / porter_a (spine_01) | depth 50 mm | 4 | 324,340,352,380 |  |
| prop_prop | high | kitchen | obj:spider | kitchen_counter_2 / spider_basket | depth 18 mm | 88 | 0-162,186,200,224,238,262,276 |  |
| rat_float | high | rat:peeler_2 | kitchen |  / kitchen_cabinets_7 | gap 36 mm | 3 | 144,150,154 |  |
| prop_prop | high | obj:bowl_1 | obj:spider | bowl_1 / spider_basket | depth 47 mm | 3 | 186,224,262 |  |
| rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged | depth 41 mm | 3 | 194,232,270 |  |
| obj_float | high | obj:sugar_jar |  |  | gap 545 mm | 3 | 374,508-510 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (head) | depth 40 mm | 3 | 466,476,486 |  |
| held_vs_surface | high | obj:ladle | prop:prop_egg_carton | dyn_ladle_merged / carton_lid | depth 34 mm | 3 | 504,520,538 |  |
| prop_prop | high | obj:egg_3 | obj:skins_1 | egg_whole / dyn_tomato_skin_merged | depth 18 mm | 149 | 308-604 |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (shinL) | depth 47 mm | 2 | 204-206 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_1 | bowl_3 / peeler_1 (ear_01R) | depth 43 mm | 2 | 242,280 |  |
| rat_float | high | rat:peeler_1 | kitchen |  / kitchen_cabinets_4 | gap 90 mm | 2 | 248,286 |  |
| held_vs_surface | high | kitchen | obj:noodles | kitchen_room_8 / noodles | depth 50 mm | 2 | 328,340 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (ear_01R) | depth 46 mm | 2 | 330-332 |  |
| held_vs_holder | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (ear_01R) | depth 33 mm | 2 | 346-348 |  |
| rat_float | high | rat:chef | kitchen |  / kitchen_counter_2 | gap 67 mm | 2 | 378,488 |  |
| held_vs_surface | high | obj:bowl_3 | obj:colander | bowl_3 / colander_body | depth 50 mm | 2 | 462-464 |  |
| held_vs_surface | high | obj:bowl_1 | obj:dish_greens | bowl_1 / dish_greens | depth 50 mm | 2 | 500,510 |  |
| held_vs_holder | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (forearmR) | depth 50 mm | 2 | 586,598 |  |
| rat_prop | high | obj:spider | rat:plater | spider_basket / plater (hips) | depth 33 mm | 3 | 170,208,246 |  |
| rat_rat | high | rat:sweeper | rat:taster | sweeper / taster (hips/shinR) | depth 30 mm | 12 | 558-580 |  |
| prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 17 mm | 75 | 570-718 |  |
| rat_sunk | high | rat:porter_a | obj:compost |  / compost_bowl | depth 43 mm | 1 | 32 |  |
| rat_float | high | rat:porter_b | obj:tasting_spoon |  | gap 61 mm | 1 | 46 |  |
| held_vs_surface | high | kitchen | obj:carton | kitchen_room_8 / carton | depth 50 mm | 1 | 74 |  |
| held_vs_surface | high | misc:arm_rest_frame__black | obj:tomato_1 | record_player__walnut_sides / tom_whole_skin | depth 37 mm | 1 | 86 |  |
| rat_float | high | rat:chopper | obj:plate_egg |  | gap 60 mm | 1 | 144 |  |
| rat_float | high | rat:peeler_1 | obj:ice_bath |  / prop_ice_bath_merged | gap 71 mm | 1 | 156 |  |
| prop_prop | high | obj:bowl_1 | obj:tomato_1 | bowl_1 / tom_blanched_skin | depth 50 mm | 1 | 186 |  |
| prop_prop | high | obj:bowl_1 | obj:tomato_2 | bowl_1 / tom_blanched_skin | depth 50 mm | 1 | 224 |  |
| rat_sunk | high | rat:peeler_2 | prop:prop_board |  / prop_board_merged | depth 38 mm | 1 | 242 |  |
| prop_prop | high | obj:bowl_1 | obj:tomato_3 | bowl_1 / tom_blanched_skin | depth 50 mm | 1 | 262 |  |
| held_vs_surface | high | obj:bowl_3 | prop:prop_egg_carton | bowl_3 / carton_lid | depth 41 mm | 1 | 346 |  |
| rat_sunk | high | rat:rope_1 | prop:props_dressing_merged |  / props_dressing_merged | depth 48 mm | 1 | 370 |  |
| rat_float | high | rat:porter_a | obj:plate_egg |  | gap 42 mm | 1 | 396 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (shinR) | depth 41 mm | 1 | 402 |  |
| rat_sunk | high | rat:taster | prop:props_dressing_merged |  / props_dressing_merged | depth 34 mm | 1 | 454 |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_cabinets_4 | gap 120 mm | 1 | 556 |  |
| rat_float | high | rat:noodle_cook | obj:bowl_1 |  | gap 77 mm | 1 | 558 |  |
| rat_prop | high | obj:bowl_1 | rat:chopper | bowl_1 / chopper (head) | depth 34 mm | 1 | 558 |  |
| rat_float | high | rat:napper | kitchen |  / kitchen_counter_2 | gap 104 mm | 1 | 566 |  |
| rat_prop | high | obj:bowl_3 | rat:chopper | bowl_3 / chopper (tail_01) | depth 35 mm | 1 | 586 |  |
| held_vs_surface | high | obj:bowl_3 | prop:prop_bowls | bowl_3 / prop_bowls_merged | depth 41 mm | 1 | 602 |  |
| prop_prop | high | obj:pot | obj:towel | prop_pot_merged / towel | depth 17 mm | 156 | 0-18,424,430-718 |  |
| prop_prop | high | kitchen | obj:compost | kitchen_counter_1 / compost_bowl | depth 17 mm | 345 | 0-592,624-718 |  |
| rat_sunk | high | rat:chef | obj:bowl_1 |  / fill | depth 33 mm | 1 | 560 |  |
| obj_float | high | obj:scallions |  |  | gap 21 mm | 36 | 0-70 |  |
| prop_prop | high | obj:egg_1 | obj:skins_1 | egg_cracked / dyn_tomato_skin_merged | depth 16 mm | 149 | 308-604 |  |
| prop_prop | high | obj:egg_2 | obj:skins_3 | egg_whole / dyn_tomato_skin_merged | depth 16 mm | 149 | 308-604 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (spine_01) | depth 18 mm | 42 | 0-78,126,370 |  |
| rat_prop | high | obj:bowl_1 | rat:whisker | bowl_1 / whisker (ear_01R) | depth 32 mm | 1 | 368 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (thighR) | depth 32 mm | 1 | 406 |  |
| held_vs_surface | high | misc:arm_rest_frame__black | obj:tomato_2 | record_player__walnut_sides / tom_whole_skin | depth 31 mm | 2 | 90-92 |  |
| needle:prop_prop | high | obj:egg_2 | obj:skins_1 | egg_whole / dyn_tomato_skin_merged | depth 22 mm | 31 | 324-384 |  |
| prop_prop | high | kitchen | obj:bowl_1 | kitchen_cabinets_13 / bowl_1 | depth 15 mm | 165 | 0-328 |  |
| held_vs_surface | high | misc:arm_rest_frame__black | obj:bowl_1 | record_player__walnut_sides / bowl_1 | depth 31 mm | 2 | 330-332 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_peeling_skin / peeler_1 (head) | depth 28 mm | 10 | 130,222-238 |  |
| rat_rat | high | rat:peeler_1 | rat:whisker | peeler_1 / whisker (hips/head) | depth 30 mm | 4 | 140,216,258,296 |  |
| rat_sunk | high | rat:chopper | prop:props_dressing_merged |  / props_dressing_merged | depth 31 mm | 1 | 228 |  |
| rat_prop | high | obj:tomato_1 | rat:taster | tom_blanched_skin / taster (hips) | depth 31 mm | 2 | 146,208 |  |
| rat_rat | high | rat:cracker_2 | rat:reader | cracker_2 / reader (head/spine_01) | depth 15 mm | 187 | 94,146,188-556 |  |
| prop_prop | high | obj:egg_1 | obj:skins_2 | egg_cracked / dyn_tomato_skin_merged | depth 15 mm | 149 | 308-604 |  |
| prop_prop | high | kitchen | obj:egg_4 | kitchen_room_8 / egg_whole | depth 29 mm | 7 | 74,166,172-174,178-182 |  |
| rat_prop | high | obj:tomato_3 | rat:whisker | tom_scored_skin / whisker (spine_01) | depth 30 mm | 3 | 210-212,296 |  |
| rat_rat | high | rat:peeler_1 | rat:reader | peeler_1 / reader (head/hips) | depth 30 mm | 5 | 560-568 |  |
| rat_rat | high | rat:seasoner | rat:whisker | seasoner / whisker (head/spine_01) | depth 28 mm | 9 | 192-196,206,212,398-400,458,606 |  |
| prop_prop | high | obj:egg_3 | obj:skins_2 | egg_whole / dyn_tomato_skin_merged | depth 14 mm | 149 | 308-604 |  |
| rat_prop | high | obj:tomato_2 | rat:taster | tom_scored_skin / taster (hips) | depth 31 mm | 1 | 144 |  |
| rat_prop | high | prop:prop_bowls | rat:plater | prop_bowls_merged / plater (head) | depth 14 mm | 215 | 0-428 |  |
| prop_prop | high | kitchen | obj:egg_3 | kitchen_room_8 / egg_whole | depth 29 mm | 7 | 74,140,146-148,152-156 |  |
| rat_float | high | rat:porter_a | prop:props_dressing_merged |  / props_dressing_merged | gap 30 mm | 1 | 24 |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_room_8 / scal_whole_roots | depth 30 mm | 3 | 72,76,82 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter_2 / cracker_2 (tail_07) | depth 24 mm | 21 | 98-100,104,108,160,164,176-178,570-594 |  |
| prop_prop | high | obj:egg_1 | obj:egg_2 | egg_whole / egg_whole | depth 14 mm | 280 | 0-82,132-606 |  |
| prop_prop | high | obj:egg_3 | obj:egg_4 | egg_whole / egg_whole | depth 14 mm | 279 | 0-132,184-606 |  |
| held_vs_surface | high | obj:bowl_2 | obj:colander | bowl_2 / colander_body | depth 30 mm | 2 | 462-464 |  |
| rat_rat | high | rat:chopper | rat:sweeper | chopper / sweeper (spine_01/tail_01) | depth 28 mm | 7 | 354-362,622-624 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (tail_03) | depth 28 mm | 7 | 556-568 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_peeling_skin / peeler_1 (head) | depth 27 mm | 9 | 130,262-276 |  |
| rat_prop | high | obj:bowl_2 | rat:whisker | bowl_2 / whisker (thighL) | depth 28 mm | 7 | 558-568,582 |  |
| rat_float | high | rat:peeler_1 | obj:bowl_1 |  | gap 30 mm | 1 | 206 |  |
| rat_prop | high | obj:tomato_3 | rat:seasoner | tom_scored_skin / seasoner (hips) | depth 30 mm | 1 | 214 |  |
| needle:prop_prop | high | obj:egg_1 | obj:egg_3 | egg_whole / egg_whole | depth 20 mm | 31 | 324-384 |  |
| needle:prop_prop | high | obj:egg_2 | obj:egg_4 | egg_whole / egg_whole | depth 20 mm | 31 | 324-384 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (head/spine_01) | depth 25 mm | 15 | 382,386-400,432,454,562-568 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter_2 / cracker_1 (tail_07) | depth 24 mm | 20 | 84-86,98-100,134,158,178,570-594 |  |
| needle:prop_prop | high | obj:egg_2 | obj:skins_2 | egg_whole / dyn_tomato_skin_merged | depth 20 mm | 31 | 324-384 |  |
| rat_prop | high | obj:tomato_2 | rat:scorer | tom_scored_skin / scorer (thighR) | depth 21 mm | 27 | 116,130,152-200 |  |
| rat_prop | high | obj:oil_dish | rat:blancher | oil_dish / blancher (tail_10) | depth 13 mm | 128 | 288-366,380-554 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (head) | depth 30 mm | 1 | 324 |  |
| needle:rat_prop | high | obj:recipe_card | rat:reader | recipe_card / reader (spine_02) | depth 22 mm | 24 | 324-342,358-384 |  |
| rat_prop | high | obj:egg_bowl | rat:chopper | egg_bowl / chopper (hips) | depth 29 mm | 2 | 140,212 |  |
| rat_prop | high | obj:tomato_3 | rat:plater | tom_scored_skin / plater (hips) | depth 30 mm | 1 | 246 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged / porter_a (spine_01) | depth 29 mm | 1 | 394 |  |
| rat_prop | high | obj:tomato_1 | rat:plater | tom_scored_skin / plater (hips) | depth 29 mm | 1 | 170 |  |
| rat_rat | high | rat:plater | rat:whisker | plater / whisker (spine_01/ear_01R) | depth 29 mm | 2 | 600-602 |  |
| rat_prop | high | obj:tomato_2 | rat:plater | tom_scored_skin / plater (hips) | depth 29 mm | 1 | 208 |  |
| needle:prop_prop | high | kitchen | obj:towel | kitchen_counter_2 / towel | depth 19 mm | 31 | 324-384 |  |
| held_vs_surface | high | obj:plating_spider | obj:pot | spider_basket / prop_pot_merged | depth 25 mm | 12 | 352-374 |  |
| prop_prop | high | kitchen | obj:tasting_spoon | kitchen_counter_2 / tasting_spoon | depth 13 mm | 360 | 0-718 |  |
| prop_prop | high | obj:egg_1 | obj:skins_3 | egg_cracked / dyn_tomato_skin_merged | depth 13 mm | 149 | 308-604 |  |
| rat_rat | high | rat:chopper | rat:cracker_1 | chopper / cracker_1 (head/hips) | depth 28 mm | 4 | 104-106,136,602 |  |
| rat_prop | high | kitchen | rat:chef | kitchen_counter_2 / chef (head) | depth 21 mm | 23 | 458-460,470-482,560,570-594 |  |
| prop_prop | high | obj:egg_2 | obj:egg_3 | egg_cracked / egg_cracked | depth 12 mm | 280 | 0-108,158-606 |  |
| prop_prop | high | kitchen | obj:ladle | kitchen_counter_2 / dyn_ladle_merged | depth 12 mm | 332 | 0-496,554-718 |  |
| prop_prop | high | kitchen | obj:brush | kitchen_counter_2 / brush | depth 12 mm | 359 | 0-584,588-718 |  |
| rat_prop | high | obj:egg_4 | rat:porter_b | egg_whole / porter_b (hips) | depth 28 mm | 1 | 410 |  |
| rat_prop | high | obj:bowl_2 | rat:chef | bowl_2 / chef (finger_4_02R) | depth 28 mm | 1 | 586 |  |
| rat_prop | high | obj:egg_3 | rat:porter_b | egg_whole / porter_b (hips) | depth 28 mm | 1 | 410 |  |
| rat_rat | high | rat:taster | rat:whisker | taster / whisker (hips/head) | depth 24 mm | 13 | 374-378,388-390,398,408-410,430,464,486-… |  |
| prop_prop | high | kitchen | obj:plating_spider | kitchen_counter_2 / dyn_spider_merged | depth 25 mm | 9 | 334-350 |  |
| rat_rat | high | rat:chef | rat:porter_a | chef / porter_a (tail_03/hips) | depth 26 mm | 5 | 396,562-568 |  |
| needle:prop_prop | high | obj:egg_3 | obj:skins_1 | egg_whole / dyn_tomato_skin_merged | depth 18 mm | 31 | 324-384 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged / noodle_cook (spine_02) | depth 21 mm | 19 | 346-348,352-380,384-386 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_1 | bowl_2 / peeler_1 (tail_01) | depth 27 mm | 2 | 242,280 |  |
| rat_float | high | rat:seasoner | kitchen |  / kitchen_counter_2 | gap 27 mm | 1 | 468 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (ear_01R/spine_01) | depth 26 mm | 4 | 562-568 |  |
| rat_rat | high | rat:porter_b | rat:reader | porter_b / reader (spine_01/handR) | depth 27 mm | 1 | 582 |  |
| prop_prop | high | obj:egg_3 | obj:skins_3 | egg_whole / dyn_tomato_skin_merged | depth 11 mm | 149 | 308-604 |  |
| rat_rat | high | rat:chopper | rat:porter_a | chopper / porter_a (hips/ear_01R) | depth 27 mm | 1 | 622 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (hips) | depth 25 mm | 7 | 372-380,388-390 |  |
| held_vs_surface | high | obj:bowl_2 | prop:prop_bowls | bowl_2 / prop_bowls_merged | depth 27 mm | 1 | 598 |  |
| prop_prop | high | kitchen | obj:wok_spoon | kitchen_counter_2 / spoon | depth 10 mm | 312 | 0-394,492-718 |  |
| needle:prop_prop | high | kitchen | obj:compost | kitchen_counter_1 / compost_bowl | depth 17 mm | 31 | 324-384 |  |
| rat_rat | high | rat:porter_a | rat:sweeper | porter_a / sweeper (spine_01/ear_01R) | depth 23 mm | 12 | 0,412-414,560-568,596,606,612-614 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 18 mm | 26 | 400,412-434,452-456,460-468,474-476,482-… |  |
| prop_prop | high | obj:oil_dish | obj:wok_eggs | oil_dish / scrambled_egg | depth 21 mm | 18 | 418-452 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (tail_13) | depth 10 mm | 55 | 0-96,114,128,328,346-348,366 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (hips) | depth 24 mm | 8 | 602-616 |  |
| rat_prop | high | obj:recipe_card | rat:cracker_1 | recipe_card / cracker_1 (tail_01) | depth 13 mm | 40 | 0-2,6-78,602 |  |
| rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (spine_01/ear_01R) | depth 25 mm | 4 | 192,196,202,206 |  |
| rat_prop | high | obj:dish_whites | rat:seasoner | dish_whites / seasoner (forearmR) | depth 26 mm | 1 | 472 |  |
| rat_prop | high | obj:bowl_3 | rat:sweeper | bowl_3 / sweeper (ear_01R) | depth 26 mm | 1 | 582 |  |
| prop_prop | high | obj:pot | obj:sponge | prop_pot_merged / dyn_sponge_merged | depth 10 mm | 156 | 0-18,424,430-718 |  |
| needle:prop_prop | high | obj:egg_1 | obj:skins_1 | egg_whole / dyn_tomato_skin_merged | depth 16 mm | 31 | 324-384 |  |
| needle:prop_prop | high | obj:egg_2 | obj:skins_3 | egg_whole / dyn_tomato_skin_merged | depth 16 mm | 31 | 324-384 |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (ear_01L/spine_01) | depth 24 mm | 6 | 408-410,606,614-616,624 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 25 mm | 5 | 206-210,216-218 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 25 mm | 5 | 246-250,256-258 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 25 mm | 5 | 284-288,294-296 |  |
| rat_float | high | rat:scorer | kitchen |  / kitchen_cabinets_4 | gap 26 mm | 1 | 226 |  |
| held_vs_holder | high | obj:oil_dish | rat:chef | oil_dish / chef (ear_01L) | depth 25 mm | 3 | 372,376-378 |  |
| held_vs_surface | high | misc:arm_rest_frame__black | obj:tomato_3 | record_player__walnut_sides / tom_whole_skin | depth 25 mm | 2 | 94-96 |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (ear_01L) | depth 25 mm | 2 | 368-370 |  |
| rat_prop | high | obj:wok_spoon | rat:taster | spoon / taster (spine_02) | depth 25 mm | 2 | 454,486 |  |
| needle:prop_prop | high | kitchen | obj:bowl_1 | kitchen_cabinets_13 / bowl_1 | depth 15 mm | 31 | 324-384 |  |
| rat_rat | high | rat:scorer | rat:whisker | scorer / whisker (hips/thighR) | depth 25 mm | 2 | 138,214 |  |
| rat_rat | high | rat:peeler_1 | rat:seasoner | peeler_1 / seasoner (spine_01/hips) | depth 25 mm | 2 | 148,596 |  |
| rat_rat | high | rat:porter_a | rat:taster | porter_a / taster (upper_armL/hips) | depth 23 mm | 6 | 396,562-568,582 |  |
| rat_prop | high | obj:wok_eggs | rat:whisker | scrambled_egg / whisker (head) | depth 19 mm | 20 | 416-454 |  |
| rat_prop | high | obj:egg_3 | rat:chopper | egg_whole / chopper (hips) | depth 25 mm | 1 | 136 |  |
| held_vs_surface | high | obj:colander | obj:plating_spider | colander_body / spider_basket | depth 25 mm | 2 | 444,456 |  |
| rat_rat | high | rat:blancher | rat:peeler_1 | blancher / peeler_1 (ear_01R/hips) | depth 25 mm | 2 | 146,206 |  |
| needle:prop_prop | high | obj:egg_1 | obj:skins_2 | egg_whole / dyn_tomato_skin_merged | depth 15 mm | 31 | 324-384 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 3 | 280-284 |  |
| prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 339 | 0-366,380-398,418-452,466-718 |  |
| rat_prop | high | obj:tomato_2 | rat:blancher | tom_scored_skin / blancher (head) | depth 24 mm | 2 | 144,196 |  |
| needle:rat_prop | high | obj:oil_dish | rat:blancher | oil_dish / blancher (upper_armR) | depth 21 mm | 13 | 324,344-356,374-382 |  |
| held_vs_holder | high | obj:ladle | rat:plater | dyn_ladle_merged / plater (head) | depth 18 mm | 21 | 498-502,506-510,514-518,522-526,532-536,… |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 240-242 |  |
| prop_prop | high | obj:egg_4 | obj:skins_1 | egg_cracked / dyn_tomato_skin_merged | depth 8 mm | 149 | 308-604 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 318-320 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets_13 / egg_bowl | depth 8 mm | 164 | 392-718 |  |
| prop_prop | high | obj:brush | prop:prop_board | brush / prop_board_merged | depth 8 mm | 359 | 0-584,588-718 |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_cabinets_13 / spider_basket | depth 21 mm | 11 | 330,354-362,366-374 |  |
| held_vs_holder | high | obj:tomato_1 | rat:porter_b | tom_whole_skin / porter_b (head) | depth 24 mm | 1 | 86 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_scored_skin / scorer (shinR) | depth 22 mm | 7 | 88-96,116,240 |  |
| rat_rat | high | rat:peeler_1 | rat:taster | peeler_1 / taster (hips/head) | depth 24 mm | 1 | 208 |  |
| rat_prop | high | obj:dish_whites | rat:chopper | dish_whites / chopper (tail_08) | depth 23 mm | 4 | 460-462,468-470 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_2 | bowl_1 / cracker_2 (head) | depth 24 mm | 1 | 556 |  |
| needle:prop_prop | high | obj:egg_3 | obj:skins_2 | egg_whole / dyn_tomato_skin_merged | depth 14 mm | 31 | 324-384 |  |
| rat_float | high | rat:taster | prop:props_dressing_merged |  / props_dressing_merged | gap 24 mm | 1 | 414 |  |
| rat_rat | high | rat:peeler_1 | rat:plater | peeler_1 / plater (hips/head) | depth 24 mm | 2 | 242,280 |  |
| rat_prop | high | obj:tomato_3 | rat:cracker_2 | tom_scored_skin / cracker_2 (upper_armR) | depth 23 mm | 2 | 210-212 |  |
| held_vs_holder | high | obj:plate_egg | rat:whisker | plate_egg / whisker (spine_02) | depth 21 mm | 8 | 400-410,416,454 |  |
| rat_rat | high | rat:chef | rat:sweeper | chef / sweeper (upper_armL/spine_02) | depth 22 mm | 4 | 562-568 |  |
| rat_rat | high | rat:scorer | rat:sweeper | scorer / sweeper (spine_01/ear_01R) | depth 21 mm | 9 | 354-362,556,616-620 |  |
| rat_prop | high | obj:egg_bowl | rat:peeler_2 | egg_bowl / peeler_2 (hips) | depth 23 mm | 2 | 142,156 |  |
| rat_prop | high | obj:recipe_card | rat:scorer | recipe_card / scorer (hips) | depth 23 mm | 1 | 212 |  |
| held_vs_holder | high | obj:egg_bowl | rat:whisker | egg_bowl / whisker (spine_02) | depth 21 mm | 7 | 370-380,390 |  |
| rat_prop | high | obj:ice_bath | rat:porter_b | prop_ice_bath_merged / porter_b (hips) | depth 23 mm | 1 | 590 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (tail_10) | depth 23 mm | 1 | 462 |  |
| rat_rat | high | rat:cracker_1 | rat:reader | cracker_1 / reader (tail_03/head) | depth 7 mm | 61 | 172,598-600,604-718 |  |
| rat_sunk | high | rat:peeler_2 | kitchen |  / kitchen_cabinets_10 | depth 23 mm | 1 | 152 |  |
| rat_prop | high | obj:tomato_3 | rat:cracker_1 | tom_scored_skin / cracker_1 (thighR) | depth 23 mm | 1 | 210 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (footR) | depth 23 mm | 1 | 116 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_b | egg_bowl / porter_b (hips) | depth 23 mm | 2 | 40-42 |  |
| rat_prop | high | obj:egg_2 | rat:porter_b | egg_whole / porter_b (thighR) | depth 23 mm | 1 | 410 |  |
| prop_prop | high | kitchen | obj:tomato_1 | kitchen_cabinets_4 / tom_blanched_skin | depth 22 mm | 3 | 186,200,372 |  |
| rat_prop | high | prop:prop_bowls | rat:peeler_1 | prop_bowls_merged / peeler_1 (hips) | depth 22 mm | 3 | 206,242,280 |  |
| rat_prop | high | obj:bowl_1 | rat:seasoner | bowl_1 / seasoner (tail_08) | depth 21 mm | 6 | 558-568 |  |
| rat_prop | high | prop:prop_egg_carton | rat:porter_b | carton_lid / porter_b (ear_01L) | depth 22 mm | 2 | 340,348 |  |
| held_vs_holder | high | obj:colander | rat:plater | prop_colander_merged / plater (spine_02) | depth 21 mm | 5 | 432-436,462-464 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (footL) | depth 16 mm | 22 | 108-110,162,558-594 |  |
| rat_rat | high | rat:porter_b | rat:taster | porter_b / taster (hips/shinR) | depth 23 mm | 1 | 586 |  |
| needle:prop_prop | high | obj:egg_1 | obj:skins_3 | egg_whole / dyn_tomato_skin_merged | depth 13 mm | 31 | 324-384 |  |
| needle:prop_prop | high | kitchen | obj:tasting_spoon | kitchen_counter_2 / tasting_spoon | depth 13 mm | 31 | 324-384 |  |
| prop_prop | high | obj:egg_4 | obj:skins_2 | egg_cracked / dyn_tomato_skin_merged | depth 6 mm | 149 | 308-604 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (forearmL) | depth 22 mm | 3 | 300-304 |  |
| rat_rat | high | rat:cracker_2 | rat:scorer | cracker_2 / scorer (hips/ear_01L) | depth 22 mm | 3 | 130-134 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (ear_01L/spine_02) | depth 22 mm | 3 | 338,352,362 |  |
| needle:rat_rat | high | rat:cracker_1 | rat:whisker | cracker_1 / whisker (thighL/tail_03) | depth 20 mm | 7 | 324,348-356,366 |  |
| rat_rat | high | rat:porter_b | rat:scorer | porter_b / scorer (chest/spine_01) | depth 22 mm | 1 | 34 |  |
| rat_prop | high | obj:tomato_2 | rat:cracker_1 | tom_scored_skin / cracker_1 (tail_11) | depth 22 mm | 1 | 128 |  |
| rat_prop | high | obj:tomato_1 | rat:whisker | tom_blanched_skin / whisker (spine_02) | depth 22 mm | 1 | 216 |  |
| prop_prop | high | kitchen | obj:noodle_clump_1 | kitchen_counter_2 / dyn_noodles_cooked_merged | depth 22 mm | 1 | 442 |  |
| needle:prop_prop | high | kitchen | obj:ladle | kitchen_counter_2 / dyn_ladle_merged | depth 12 mm | 31 | 324-384 |  |
| rat_prop | high | obj:carton | rat:whisker | carton / whisker (footR) | depth 11 mm | 34 | 394,490,494-556 |  |
| rat_prop | high | obj:carton | rat:peeler_1 | carton / peeler_1 (hips) | depth 16 mm | 19 | 220,224-238,260-276,298 |  |
| needle:prop_prop | high | obj:egg_1 | obj:egg_2 | egg_whole / egg_whole | depth 12 mm | 31 | 324-384 |  |
| needle:prop_prop | high | obj:egg_2 | obj:egg_3 | egg_whole / egg_whole | depth 12 mm | 31 | 324-384 |  |
| needle:prop_prop | high | obj:egg_3 | obj:egg_4 | egg_whole / egg_whole | depth 12 mm | 31 | 324-384 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (tail_03) | depth 22 mm | 1 | 128 |  |
| held_vs_surface | high | kitchen | obj:egg_2 | kitchen_counter_2 / egg_whole | depth 21 mm | 3 | 112,116-118 |  |
| held_vs_surface | high | kitchen | obj:egg_3 | kitchen_counter_2 / egg_whole | depth 21 mm | 3 | 138,142-144 |  |
| prop_prop | high | kitchen | obj:chopsticks | kitchen_counter_2 / dyn_chopsticks_a | depth 5 mm | 355 | 0-212,224-718 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets_4 / dyn_chopsticks_a | depth 5 mm | 360 | 0-718 |  |
| held_vs_surface | high | kitchen | obj:egg_1 | kitchen_counter_2 / egg_whole | depth 21 mm | 2 | 90-92 |  |
| prop_prop | high | kitchen | obj:wok_eggs | kitchen_counter_2 / scrambled_egg | depth 15 mm | 19 | 418-452,456 |  |
| held_vs_surface | high | kitchen | obj:egg_4 | kitchen_counter_2 / egg_whole | depth 21 mm | 3 | 164,168-170 |  |
| rat_rat | high | rat:reader | rat:scorer | reader / scorer (spine_02/spine_01) | depth 21 mm | 1 | 212 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 21 mm | 2 | 134-136 |  |
| rat_rat | high | rat:chef | rat:whisker | chef / whisker (thighR/hips) | depth 21 mm | 2 | 390,588 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 21 mm | 2 | 160-162 |  |
| held_vs_holder | high | obj:plate_egg | rat:taster | plate_egg / taster (spine_02) | depth 21 mm | 2 | 460-462 |  |
| rat_prop | high | obj:tomato_2 | rat:cracker_2 | tom_scored_skin / cracker_2 (ear_01R) | depth 21 mm | 2 | 102,136 |  |
| needle:rat_rat | high | rat:blancher | rat:seasoner | blancher / seasoner (head/hips) | depth 21 mm | 2 | 324,342 |  |
| needle:rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (head/head) | depth 20 mm | 5 | 348-356 |  |
| held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 21 mm | 1 | 110 |  |
| needle:prop_prop | high | obj:egg_3 | obj:skins_3 | egg_whole / dyn_tomato_skin_merged | depth 11 mm | 31 | 324-384 |  |
| held_vs_holder | high | obj:dish_whites | rat:taster | dish_whites / taster (neck) | depth 20 mm | 2 | 428,432 |  |
| prop_prop | high | kitchen | obj:egg_2 | kitchen_counter_2 / egg_whole | depth 19 mm | 6 | 114,120-122,126-130 |  |
| rat_rat | high | rat:peeler_2 | rat:taster | peeler_2 / taster (hips/ear_01R) | depth 21 mm | 1 | 596 |  |
| rat_prop | high | obj:tomato_3 | rat:taster | tom_scored_skin / taster (head) | depth 20 mm | 3 | 216-220 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (tail_14/thighR) | depth 19 mm | 5 | 132,136,258,296,596 |  |
| needle:prop_prop | high | kitchen | obj:brush | kitchen_counter_2 / brush | depth 11 mm | 31 | 324-384 |  |
| rat_rat | high | rat:chopper | rat:taster | chopper / taster (spine_02/ear_01L) | depth 19 mm | 6 | 146,202,222,372,378-380 |  |
| held_vs_holder | high | obj:compost | rat:porter_a | compost_bowl / porter_a (chest) | depth 19 mm | 6 | 612-622 |  |
| needle:prop_prop | high | kitchen | obj:wok_spoon | kitchen_counter_2 / spoon | depth 10 mm | 31 | 324-384 |  |
| prop_prop | high | kitchen | obj:egg_1 | kitchen_counter_2 / egg_whole | depth 19 mm | 5 | 88,94-96,102-104 |  |
| rat_prop | high | obj:oil_dish | rat:scorer | oil_dish / scorer (tail_11) | depth 20 mm | 1 | 202 |  |
| prop_prop | high | obj:carton | obj:noodles | carton / dyn_noodles_cooked_merged | depth 17 mm | 10 | 438-456 |  |
| rat_prop | high | obj:tomato_1 | rat:seasoner | tom_scored_skin / seasoner (ear_01L) | depth 20 mm | 1 | 148 |  |
| rat_prop | high | obj:tomato_3 | rat:scorer | tom_scored_skin / scorer (tail_01) | depth 20 mm | 1 | 230 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_counter_2 / dyn_spider_merged | depth 16 mm | 13 | 176,196-198,202,206,214,234-236,240,244,… |  |
| held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_counter_2 / tom_blanched_skin | depth 19 mm | 4 | 90,148,250,260 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged / peeler_2 (shinL) | depth 19 mm | 4 | 242-244,282,320 |  |
| rat_prop | high | obj:ice_bath | rat:plater | prop_ice_bath_merged / plater (chest) | depth 19 mm | 4 | 494,510-514 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_blanched_skin / peeler_2 (head) | depth 19 mm | 3 | 264,270,278 |  |
| held_vs_surface | high | obj:carton | obj:tomato_1 | carton / tom_blanched_skin | depth 20 mm | 1 | 218 |  |
| prop_prop | high | obj:carton | obj:colander | carton / colander_body | depth 16 mm | 12 | 438-460 |  |
| held_vs_holder | high | obj:pot | rat:porter_a | prop_pot_merged / porter_a (thighR) | depth 19 mm | 2 | 48,392 |  |
| held_vs_surface | high | kitchen | obj:tomato_1 | kitchen_counter_2 / tom_peeled_flesh | depth 19 mm | 3 | 152,238,242 |  |
| rat_rat | high | rat:peeler_1 | rat:scorer | peeler_1 / scorer (tail_14/hips) | depth 17 mm | 8 | 302-306,560-568 |  |
| rat_prop | high | obj:skins_1 | rat:porter_b | dyn_tomato_skin_merged / porter_b (hips) | depth 19 mm | 1 | 410 |  |
| obj_float | high | obj:tomato_1 |  |  | gap 17 mm | 8 | 154-168 |  |
| rat_rat | high | rat:chef | rat:cracker_2 | chef / cracker_2 (thighL/spine_01) | depth 19 mm | 1 | 454 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged / chopper (head) | depth 19 mm | 3 | 330-334 |  |
| held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged / prop_board_merged | depth 19 mm | 2 | 332-334 |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_cabinets_22 | depth 19 mm | 1 | 336 |  |
| rat_prop | high | obj:plating_spider | rat:plater | spider_basket / plater (tail_08) | depth 19 mm | 1 | 446 |  |
| rat_prop | high | obj:bowl_3 | rat:cracker_2 | bowl_3 / cracker_2 (ear_01R) | depth 18 mm | 6 | 558-568 |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged / porter_a (thighR) | depth 19 mm | 3 | 412,620-622 |  |
| rat_rat | high | rat:cracker_1 | rat:plater | cracker_1 / plater (tail_05/thighL) | depth 19 mm | 3 | 454-456,460 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 17 mm | 8 | 230-234,272-274,310-312,318 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged / plater (spine_01) | depth 18 mm | 3 | 432-436 |  |
| rat_prop | high | obj:egg_4 | rat:porter_a | egg_whole / porter_a (head) | depth 19 mm | 2 | 72-74 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_board | tom_peeled_flesh / prop_board_merged | depth 19 mm | 2 | 282-284 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_peeled_flesh / prop_board_merged | depth 19 mm | 1 | 242 |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 19 mm | 2 | 84,100 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged / chopper (tail_07) | depth 18 mm | 4 | 332,336,356-358 |  |
| needle:rat_prop | high | kitchen | rat:chopper | kitchen_counter_1 / chopper (tail_14) | depth 16 mm | 10 | 348,356-360,364-370,380-382 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (head) | depth 16 mm | 9 | 88-98,128-130,372 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (head) | depth 18 mm | 2 | 382,388 |  |
| rat_prop | high | obj:egg_3 | rat:porter_a | egg_whole / porter_a (head) | depth 18 mm | 2 | 72-74 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (ear_01R) | depth 18 mm | 2 | 72-74 |  |
| prop_prop | high | obj:pot | obj:tomato_3 | prop_pot_merged / tom_blanched_skin | depth 18 mm | 1 | 270 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_board | tom_whole_skin / prop_board_merged | depth 18 mm | 1 | 372 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (ear_01L) | depth 18 mm | 2 | 72-74 |  |
| needle:prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 31 | 324-384 |  |
| held_vs_surface | high | obj:tomato_3 | prop:prop_board | tom_peeled_flesh / prop_board_merged | depth 18 mm | 1 | 320 |  |
| needle:prop_prop | high | obj:egg_4 | obj:skins_1 | egg_whole / dyn_tomato_skin_merged | depth 8 mm | 31 | 324-384 |  |
| needle:prop_prop | high | obj:egg_1 | obj:egg_4 | egg_whole / egg_whole | depth 8 mm | 31 | 324-384 |  |
| rat_prop | high | obj:carton | rat:seasoner | carton / seasoner (forearmR) | depth 16 mm | 6 | 558-568 |  |
| rat_prop | high | obj:pot | rat:blancher | prop_pot_merged / blancher (spine_02) | depth 16 mm | 7 | 44,174,194,212,232,250,270 |  |
| rat_rat | high | rat:chef | rat:porter_b | chef / porter_b (forearmL/head) | depth 18 mm | 2 | 46,74 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 2 | 72-74 |  |
| rat_rat | high | rat:scorer | rat:seasoner | scorer / seasoner (spine_01/tail_03) | depth 18 mm | 1 | 146 |  |
| rat_sunk | high | rat:porter_a | obj:bowl_3 |  | depth 18 mm | 1 | 406 |  |
| held_vs_holder | high | obj:tomato_2 | rat:porter_b | tom_whole_skin / porter_b (head) | depth 18 mm | 1 | 92 |  |
| prop_prop | high | obj:carton | obj:noodle_clump_1 | carton / dyn_noodles_cooked_merged | depth 18 mm | 1 | 442 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged / blancher (head) | depth 6 mm | 36 | 164-168,172-178,190-198,202-206,210-216,… |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (hips/tail_09) | depth 17 mm | 2 | 454,560 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_board | tom_whole_skin / prop_board_merged | depth 17 mm | 1 | 372 |  |
| rat_prop | high | obj:egg_bowl | rat:plater | egg_bowl / plater (shoulderL) | depth 17 mm | 1 | 434 |  |
| rat_prop | high | prop:prop_serving_plate | rat:seasoner | prop_serving_plate_merged / seasoner (thighL) | depth 17 mm | 1 | 470 |  |
| rat_rat | high | rat:reader | rat:whisker | reader / whisker (spine_02/chest) | depth 17 mm | 2 | 188,558 |  |
| rat_prop | high | prop:prop_board | rat:porter_b | prop_board_merged / porter_b (tail_09) | depth 14 mm | 10 | 0-4,32,570-580 |  |
| held_vs_holder | high | obj:pot | rat:porter_b | prop_pot_merged / porter_b (thighL) | depth 17 mm | 2 | 48,392 |  |
| rat_rat | high | rat:blancher | rat:scorer | blancher / scorer (spine_01/thighR) | depth 17 mm | 2 | 144,196 |  |
| rat_prop | high | obj:wok | rat:chopper | prop_wok_merged / chopper (hips) | depth 17 mm | 1 | 594 |  |
| needle:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (thighL) | depth 10 mm | 22 | 342-384 |  |
| rat_prop | high | obj:carton | rat:noodle_cook | carton / noodle_cook (tail_08) | depth 17 mm | 1 | 336 |  |
| rat_prop | high | obj:pot | rat:reader | prop_pot_merged / reader (hips) | depth 16 mm | 3 | 40,400-402 |  |
| rat_rat | high | rat:blancher | rat:cracker_2 | blancher / cracker_2 (head/spine_02) | depth 17 mm | 1 | 280 |  |
| rat_prop | high | obj:pot | rat:whisker | prop_pot_merged / whisker (spine_01) | depth 17 mm | 1 | 38 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / carton_lid | depth 5 mm | 36 | 0-70 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged / spider_basket | depth 14 mm | 8 | 354,358-360,366-368,372-374,442 |  |
| rat_sunk | high | rat:scallion_cut | obj:dish_greens |  / fill | depth 17 mm | 1 | 502 |  |
| rat_rat | high | rat:blancher | rat:reader | blancher / reader (spine_02/thighL) | depth 17 mm | 1 | 558 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (handR) | depth 16 mm | 3 | 172-174,178 |  |
| rat_prop | high | obj:tomato_1 | rat:blancher | tom_scored_skin / blancher (head) | depth 16 mm | 2 | 146,206 |  |
| rat_prop | high | obj:pot | rat:porter_a | prop_pot_merged / porter_a (neck) | depth 16 mm | 1 | 16 |  |
| rat_prop | high | obj:carton | rat:blancher | carton / blancher (forearmL) | depth 16 mm | 1 | 586 |  |
| obj_no_support | high | obj:plating_spider |  |  |  | 300 | 0-328,446-448,452-454,458-718 |  |
| rat_prop | high | misc:arm_rest_frame__black | rat:taster | record_player__walnut_sides / taster (tail_14) | depth 16 mm | 2 | 456,460 |  |
| obj_no_support | high | obj:egg_1 |  |  |  | 56 | 608-718 |  |
| obj_no_support | high | obj:egg_2 |  |  |  | 56 | 608-718 |  |
| obj_no_support | high | obj:egg_3 |  |  |  | 56 | 608-718 |  |
| obj_no_support | high | obj:egg_4 |  |  |  | 56 | 608-718 |  |
| held_vs_surface | high | obj:egg_bowl | obj:oil_dish | egg_bowl / oil_dish | depth 16 mm | 1 | 378 |  |
| rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (shoulderL/tail_14) | depth 16 mm | 1 | 602 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_1 | cracker_1 / peeler_1 (ear_01R/hips) | depth 16 mm | 3 | 258,296,596 |  |
| prop_prop | high | obj:pot | obj:tomato_2 | prop_pot_merged / tom_blanched_skin | depth 16 mm | 1 | 232 |  |
| needle:prop_prop | high | obj:egg_4 | obj:skins_2 | egg_whole / dyn_tomato_skin_merged | depth 6 mm | 31 | 324-384 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_1 | spoon / peeler_1 (forearmL) | depth 6 mm | 32 | 492-554 |  |
| rat_prop | high | obj:egg_4 | rat:scorer | egg_whole / scorer (forearmR) | depth 16 mm | 1 | 604 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged / peeler_2 (spine_01) | depth 15 mm | 4 | 226-228,232,236 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (head) | depth 16 mm | 1 | 152 |  |
| rat_rat | high | rat:peeler_2 | rat:reader | peeler_2 / reader (ear_01L/head) | depth 14 mm | 5 | 560-568 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged / peeler_1 (thighL) | depth 14 mm | 7 | 144,212-214,250,254,288,292 |  |
| rat_prop | high | obj:recipe_card | rat:taster | recipe_card / taster (spine_01) | depth 15 mm | 2 | 454,466 |  |
| rat_sunk | high | rat:porter_a | obj:bowl_1 |  | depth 15 mm | 1 | 402 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (upper_armR/spine_01) | depth 15 mm | 1 | 582 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged / porter_b (shinL) | depth 15 mm | 2 | 16,378 |  |
| rat_prop | high | obj:ice_bath | rat:scorer | prop_ice_bath_merged / scorer (thighL) | depth 15 mm | 2 | 142,216 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_blanched_skin / cracker_2 (head) | depth 15 mm | 1 | 216 |  |
| needle:prop_prop | high | kitchen | obj:chopsticks | kitchen_counter_2 / dyn_chopsticks_a | depth 5 mm | 31 | 324-384 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets_4 / dyn_chopsticks_a | depth 5 mm | 31 | 324-384 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged / scorer (head) | depth 15 mm | 2 | 104-106 |  |
| rat_prop | high | obj:wok | rat:plater | prop_wok_merged / plater (spine_01) | depth 15 mm | 1 | 434 |  |
| rat_prop | high | obj:egg_bowl | rat:reader | egg_bowl / reader (head) | depth 15 mm | 1 | 370 |  |
| rat_prop | high | obj:egg_1 | rat:porter_b | egg_whole / porter_b (shinR) | depth 15 mm | 1 | 410 |  |
| rat_prop | high | obj:colander | rat:taster | colander_body / taster (spine_02) | depth 15 mm | 1 | 434 |  |
| rat_rat | high | rat:cracker_2 | rat:taster | cracker_2 / taster (tail_14/spine_01) | depth 15 mm | 1 | 466 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged / peeler_2 (spine_01) | depth 14 mm | 3 | 266,270,276 |  |
| rat_prop | high | obj:dish_whites | rat:porter_a | dish_whites / porter_a (shinR) | depth 15 mm | 1 | 418 |  |
| rat_prop | high | obj:dish_whites | rat:whisker | dish_whites / whisker (tail_09) | depth 15 mm | 1 | 456 |  |
| rat_rat | high | rat:chef | rat:peeler_1 | chef / peeler_1 (tail_13/head) | depth 15 mm | 1 | 596 |  |
| rat_rat | high | rat:cracker_2 | rat:plater | cracker_2 / plater (tail_11/tail_01) | depth 14 mm | 2 | 448,460 |  |
| rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged / peeler_2 (thighL) | depth 14 mm | 3 | 264-268 |  |
| needle:prop_prop | high | obj:brush | prop:prop_board | brush / prop_board_merged | depth 5 mm | 31 | 324-384 |  |
| held_vs_surface | high | obj:bowl_3 | obj:carton | bowl_3 / carton | depth 14 mm | 1 | 586 |  |
| needle:rat_prop | high | prop:prop_bowls | rat:plater | prop_bowls_merged / plater (head) | depth 14 mm | 2 | 324,384 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (tail_14/shoulderL) | depth 14 mm | 1 | 340 |  |
| prop_prop | high | obj:pot | obj:tomato_1 | prop_pot_merged / tom_blanched_skin | depth 14 mm | 1 | 194 |  |
| rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (head/spine_01) | depth 13 mm | 4 | 458,468,472,584 |  |
| held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged / spider_basket | depth 13 mm | 3 | 194,232,270 |  |
| rat_rat | high | rat:porter_b | rat:sweeper | porter_b / sweeper (thighL/tail_10) | depth 14 mm | 2 | 2,28 |  |
| needle:rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter_2 / peeler_1 (finger_4_02R) | depth 12 mm | 5 | 324,372-378 |  |
| rat_prop | high | obj:oil_dish | rat:noodle_cook | oil_dish / noodle_cook (forearmL) | depth 14 mm | 1 | 340 |  |
| rat_prop | high | obj:pot | rat:chopper | prop_pot_merged / chopper (spine_01) | depth 13 mm | 2 | 32-34 |  |
| rat_rat | high | rat:chopper | rat:peeler_2 | chopper / peeler_2 (upper_armL/spine_01) | depth 13 mm | 2 | 132,154 |  |
| rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (tail_03/shoulderL) | depth 14 mm | 1 | 202 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_quartered_3_1 / chopper (head) | depth 14 mm | 1 | 370 |  |
| needle:rat_prop | high | misc:letterboard | rat:peeler_1 | ? / peeler_1 (tail_11) | depth 10 mm | 12 | 346,358-368,372-378,382 |  |
| rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (ear_01L/tail_01) | depth 12 mm | 5 | 560-568 |  |
| held_vs_surface | high | obj:compost | prop:prop_board | compost_bowl / prop_board_merged | depth 13 mm | 2 | 596-598 |  |
| held_vs_surface | high | kitchen | obj:pot | kitchen_counter_6 / prop_pot_merged | depth 12 mm | 5 | 38,44,48,392,396 |  |
| rat_rat | high | rat:porter_b | rat:seasoner | porter_b / seasoner (thighR/head) | depth 13 mm | 1 | 380 |  |
| rat_rat | high | rat:chef | rat:reader | chef / reader (finger_1_02L/thighR) | depth 13 mm | 1 | 454 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (finger_1_02R) | depth 13 mm | 2 | 82,96 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeling_skin / peeler_2 (upper_armL) | depth 13 mm | 2 | 228,236 |  |
| rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (thighL) | depth 13 mm | 1 | 584 |  |
| rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged / cracker_2 (spine_02) | depth 13 mm | 2 | 400-402 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:porter_b | prop_scallion_dishes_merged / porter_b (thighR) | depth 13 mm | 1 | 26 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (tail_14/spine_02) | depth 13 mm | 1 | 602 |  |
| needle:rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (head) | depth 13 mm | 1 | 324 |  |
| rat_prop | high | obj:dish_greens | rat:cracker_1 | dish_greens / cracker_1 (tail_05) | depth 12 mm | 4 | 512-518 |  |
| rat_prop | high | obj:carton | rat:porter_a | carton / porter_a (thighL) | depth 12 mm | 2 | 404-406 |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (tail_03/shoulderR) | depth 13 mm | 1 | 596 |  |
| rat_prop | high | obj:wok | rat:porter_b | prop_wok_merged / porter_b (thighR) | depth 13 mm | 1 | 74 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_a | peeler_1 / porter_a (tail_10/tail_01) | depth 12 mm | 1 | 408 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_b | peeler_2 / porter_b (spine_01/thighR) | depth 12 mm | 1 | 582 |  |
| rat_sunk | high | rat:porter_b | obj:compost |  / compost_contents | depth 12 mm | 1 | 410 |  |
| held_vs_surface | high | obj:knife | obj:tomato_3 | dyn_knife_merged / tom_peeled_flesh | depth 12 mm | 1 | 334 |  |
| rat_prop | high | obj:dish_whites | rat:porter_b | dish_whites / porter_b (footR) | depth 12 mm | 1 | 24 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (shinR) | depth 12 mm | 2 | 394-396 |  |
| rat_prop | high | obj:oil_dish | rat:chopper | oil_dish / chopper (tail_08) | depth 12 mm | 2 | 146,218 |  |
| held_vs_surface | high | obj:carton | obj:plating_spider | carton / spider_basket | depth 12 mm | 1 | 442 |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (neck) | depth 11 mm | 2 | 378,390 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged / scorer (finger_4_02R) | depth 12 mm | 1 | 102 |  |
| held_vs_surface | high | misc:letterboard | obj:wok_spoon | ? / spoon | depth 10 mm | 6 | 470,474-482 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (finger_3_02R) | depth 11 mm | 3 | 146-148,152 |  |
| rat_prop | high | obj:dish_whites | rat:sweeper | dish_whites / sweeper (ear_01R) | depth 12 mm | 1 | 422 |  |
| rat_prop | high | prop:prop_bowls | rat:chopper | prop_bowls_merged / chopper (thighL) | depth 11 mm | 1 | 598 |  |
| rat_prop | high | misc:letterboard | rat:chef | ? / chef (handL) | depth 10 mm | 5 | 462,470-476 |  |
| rat_prop | high | obj:spider | rat:peeler_2 | spider_basket / peeler_2 (tail_11) | depth 11 mm | 1 | 318 |  |
| rat_rat | high | rat:chopper | rat:reader | chopper / reader (tail_07/thighR) | depth 11 mm | 1 | 602 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 6 mm | 18 | 334-368 |  |
| rat_prop | high | prop:prop_board | rat:plater | prop_board_merged / plater (tail_11) | depth 11 mm | 1 | 548 |  |
| needle:rat_rat | high | rat:cracker_2 | rat:reader | cracker_2 / reader (tail_14/shinL) | depth 8 mm | 12 | 324-326,366-384 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged / peeler_1 (head) | depth 11 mm | 2 | 304-306 |  |
| rat_rat | high | rat:chef | rat:plater | chef / plater (tail_13/upper_armL) | depth 10 mm | 4 | 562-568 |  |
| rat_rat | high | rat:noodle_cook | rat:peeler_1 | noodle_cook / peeler_1 (finger_4_02L/thighL) | depth 11 mm | 1 | 596 |  |
| held_vs_holder | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (head) | depth 10 mm | 3 | 342-346 |  |
| rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (toeL) | depth 11 mm | 2 | 122,126 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (head) | depth 9 mm | 6 | 328-338 |  |
| held_vs_holder | high | obj:wok_spoon | rat:taster | spoon / taster (shoulderR) | depth 11 mm | 1 | 470 |  |
| rat_rat | high | rat:noodle_cook | rat:seasoner | noodle_cook / seasoner (ear_01L/head) | depth 11 mm | 1 | 596 |  |
| held_vs_surface | high | obj:noodles | obj:oil_dish | noodles / oil_dish | depth 11 mm | 1 | 340 |  |
| rat_prop | high | obj:bowl_2 | rat:sweeper | bowl_2 / sweeper (shinR) | depth 9 mm | 7 | 558-568,582 |  |
| rat_prop | high | prop:prop_board | rat:cracker_1 | prop_board_merged / cracker_1 (finger_4_02R) | depth 10 mm | 2 | 128,180 |  |
| rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (tail_14/thighR) | depth 11 mm | 1 | 46 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged / chef (footL) | depth 10 mm | 1 | 558 |  |
| needle:rat_rat | high | rat:blancher | rat:taster | blancher / taster (head/head) | depth 9 mm | 5 | 324,348-354 |  |
| rat_prop | high | obj:scallions | rat:peeler_2 | scal_whole_stalks / peeler_2 (head) | depth 10 mm | 1 | 76 |  |
| held_vs_surface | high | obj:pot | obj:sponge | prop_pot_merged / dyn_sponge_merged | depth 10 mm | 2 | 426-428 |  |
| rat_prop | high | prop:prop_serving_plate | rat:noodle_cook | prop_serving_plate_merged / noodle_cook (toeL) | depth 10 mm | 1 | 328 |  |
| held_vs_surface | high | obj:oil_dish | obj:wok_spoon | oil_dish / spoon | depth 10 mm | 1 | 398 |  |
| needle:obj_no_support | high | obj:plating_spider |  |  |  | 31 | 324-384 |  |
| needle:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets_13 / blancher (tail_08) | depth 8 mm | 8 | 350-354,374-382 |  |
| prop_prop | high | obj:noodle_clump_1 | obj:noodles | dyn_noodles_cooked_merged / dyn_noodles_cooked_merged | depth 10 mm | 1 | 442 |  |
| rat_rat | high | rat:chopper | rat:porter_b | chopper / porter_b (thighL/thighL) | depth 10 mm | 1 | 598 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged / peeler_1 (head) | depth 9 mm | 2 | 304-306 |  |
| rat_prop | high | misc:letterboard | rat:cracker_2 | ? / cracker_2 (tail_02) | depth 10 mm | 1 | 132 |  |
| rat_prop | high | obj:sponge | rat:porter_a | dyn_sponge_merged / porter_a (tail_08) | depth 10 mm | 1 | 16 |  |
| rat_rat | high | rat:porter_a | rat:seasoner | porter_a / seasoner (tail_03/shinR) | depth 10 mm | 1 | 46 |  |
| rat_prop | high | prop:prop_candle | rat:taster | candle_wax / taster (thighL) | depth 10 mm | 1 | 484 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (thighR) | depth 9 mm | 3 | 302,308,316 |  |
| rat_prop | high | misc:posters | rat:plater | ? / plater (ear_01R) | depth 9 mm | 2 | 528-530 |  |
| rat_prop | high | obj:dish_greens | rat:cracker_2 | dish_greens / cracker_2 (thighR) | depth 10 mm | 1 | 510 |  |
| held_vs_surface | high | obj:oil_dish | obj:tomato_1 | oil_dish / tom_scored_skin | depth 9 mm | 1 | 146 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_2 | cracker_1 / peeler_2 (upper_armR/tail_14) | depth 9 mm | 2 | 138,596 |  |
| rat_rat | high | rat:noodle_cook | rat:taster | noodle_cook / taster (ear_01R/head) | depth 9 mm | 2 | 338-340 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (footR) | depth 9 mm | 3 | 336,400-402 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 4 | 72-78 |  |
| prop_prop | high | obj:bowl_3 | obj:plating_spider | bowl_3 / dyn_spider_merged | depth 9 mm | 1 | 350 |  |
| held_vs_holder | high | obj:wok_spoon | rat:whisker | spoon / whisker (head) | depth 8 mm | 4 | 396-398,488-490 |  |
| rat_rat | high | rat:cracker_2 | rat:sweeper | cracker_2 / sweeper (spine_02/ear_01L) | depth 9 mm | 1 | 582 |  |
| rat_prop | high | obj:carton | rat:cracker_1 | carton / cracker_1 (tail_14) | depth 8 mm | 3 | 82,86,136 |  |
| needle:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (hips/head) | depth 8 mm | 3 | 324,328,336 |  |
| rat_prop | high | misc:letterboard | rat:porter_a | ? / porter_a (thighL) | depth 9 mm | 2 | 36,608 |  |
| rat_prop | high | obj:egg_bowl | rat:seasoner | egg_bowl / seasoner (head) | depth 9 mm | 1 | 472 |  |
| held_vs_surface | high | misc:letterboard | obj:plate_egg | ? / plate_egg | depth 8 mm | 2 | 458-460 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (thighL) | depth 9 mm | 1 | 58 |  |
| rat_prop | high | misc:letterboard | rat:cracker_1 | ? / cracker_1 (tail_05) | depth 9 mm | 1 | 158 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged / peeler_1 (head) | depth 8 mm | 2 | 304-306 |  |
| rat_prop | high | misc:posters | rat:porter_a | ? / porter_a (tail_01) | depth 8 mm | 1 | 40 |  |
| rat_rat | high | rat:porter_a | rat:whisker | porter_a / whisker (tail_14/upper_armR) | depth 8 mm | 1 | 582 |  |
| held_vs_holder | high | obj:bowl_3 | rat:blancher | bowl_3 / blancher (finger_1_02R) | depth 8 mm | 1 | 586 |  |
| held_vs_holder | high | obj:tomato_3 | rat:porter_b | tom_whole_calyx / porter_b (upper_armR) | depth 8 mm | 1 | 96 |  |
| rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged / cracker_2 (finger_4_02L) | depth 8 mm | 1 | 154 |  |
| held_vs_surface | high | obj:noodles | obj:plate_egg | noodles / plate_egg | depth 8 mm | 1 | 340 |  |
| rat_prop | high | obj:ice_bath | rat:whisker | prop_ice_bath_merged / whisker (tail_01) | depth 8 mm | 1 | 486 |  |
| held_vs_surface | high | obj:chopsticks | obj:egg_4 | dyn_chopsticks_a / egg_whole | depth 8 mm | 1 | 168 |  |
| rat_prop | high | obj:bowl_2 | rat:blancher | bowl_2 / blancher (thighL) | depth 6 mm | 7 | 556-568 |  |
| rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged / seasoner (spine_01) | depth 8 mm | 1 | 46 |  |
| rat_prop | high | prop:prop_bowls | rat:porter_a | prop_bowls_merged / porter_a (head) | depth 8 mm | 1 | 58 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chopper | prop_serving_plate_merged / chopper (shinR) | depth 8 mm | 1 | 142 |  |
| rat_prop | high | obj:sugar_jar | rat:blancher | sugar_contents / blancher (thighR) | depth 8 mm | 1 | 494 |  |
| held_vs_holder | high | obj:bowl_3 | rat:whisker | bowl_3 / whisker (forearmR) | depth 7 mm | 2 | 586,602 |  |
| rat_rat | high | rat:chopper | rat:whisker | chopper / whisker (upper_armR/tail_14) | depth 7 mm | 2 | 384,398 |  |
| rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (upper_armR/tail_11) | depth 8 mm | 1 | 130 |  |
| rat_rat | high | rat:reader | rat:taster | reader / taster (forearmR/shinL) | depth 8 mm | 1 | 454 |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (head/head) | depth 7 mm | 2 | 198,202 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged / tom_peeled_flesh | depth 7 mm | 2 | 336-338 |  |
| rat_prop | high | obj:pot | rat:cracker_1 | prop_pot_merged / cracker_1 (spine_01) | depth 7 mm | 2 | 38,402 |  |
| held_vs_surface | high | kitchen | obj:plate_egg | kitchen_counter_2 / plate_egg | depth 7 mm | 2 | 456,464 |  |
| rat_prop | high | obj:pot | rat:taster | prop_pot_merged / taster (spine_01) | depth 7 mm | 1 | 46 |  |
| held_vs_surface | high | obj:oil_dish | obj:tomato_3 | oil_dish / tom_scored_skin | depth 7 mm | 1 | 216 |  |
| needle:rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter_2 / cracker_1 (tail_11) | depth 7 mm | 1 | 340 |  |
| rat_prop | high | obj:tomato_2 | rat:whisker | tom_blanched_skin / whisker (tail_14) | depth 7 mm | 1 | 258 |  |
| rat_prop | high | obj:colander | rat:chef | colander_body / chef (head) | depth 7 mm | 1 | 434 |  |
| rat_prop | high | prop:prop_serving_plate | rat:whisker | prop_serving_plate_merged / whisker (tail_05) | depth 4 mm | 8 | 418-422,438-444,448 |  |
| rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged / seasoner (hips) | depth 6 mm | 1 | 194 |  |
| rat_prop | high | obj:recipe_card | rat:chef | recipe_card / chef (head) | depth 6 mm | 1 | 454 |  |
| held_vs_surface | high | obj:noodles | obj:pot | noodles / prop_pot_merged | depth 6 mm | 1 | 348 |  |
| rat_prop | high | prop:prop_scallion_board | rat:porter_b | scallion_board / porter_b (tail_14) | depth 6 mm | 2 | 24-26 |  |
| held_vs_holder | high | obj:compost | rat:sweeper | compost_bowl / sweeper (ear_01R) | depth 6 mm | 2 | 594,618 |  |
| rat_prop | high | obj:egg_3 | rat:scorer | egg_whole / scorer (upper_armR) | depth 6 mm | 1 | 604 |  |
| rat_prop | high | misc:letterboard | rat:porter_b | ? / porter_b (thighR) | depth 6 mm | 1 | 406 |  |
| rat_prop | high | obj:skins_3 | rat:scorer | dyn_tomato_skin_merged / scorer (thighR) | depth 6 mm | 1 | 614 |  |
| held_vs_holder | high | obj:plating_spider | rat:noodle_cook | dyn_spider_merged / noodle_cook (head) | depth 6 mm | 2 | 330-332 |  |
| rat_prop | high | obj:colander | rat:plater | colander_body / plater (head) | depth 6 mm | 1 | 460 |  |
| rat_prop | high | obj:wok_eggs | rat:taster | scrambled_egg / taster (footL) | depth 6 mm | 1 | 414 |  |
| rat_prop | high | obj:skins_2 | rat:scorer | dyn_tomato_skin_merged / scorer (thighR) | depth 6 mm | 1 | 614 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_2 | egg_whole / cracker_2 (tail_11) | depth 6 mm | 1 | 86 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (thighL) | depth 6 mm | 1 | 400 |  |
| held_vs_surface | high | kitchen | obj:compost | kitchen_counter_1 / compost_bowl | depth 6 mm | 1 | 622 |  |
| held_vs_surface | high | obj:chopsticks | obj:egg_3 | dyn_chopsticks_a / egg_whole | depth 6 mm | 1 | 142 |  |
| rat_prop | high | prop:prop_bowls | rat:whisker | prop_bowls_merged / whisker (hips) | depth 6 mm | 1 | 600 |  |
| rat_prop | high | obj:skins_1 | rat:scorer | dyn_tomato_skin_merged / scorer (thighR) | depth 6 mm | 1 | 614 |  |
| held_vs_surface | high | obj:dish_greens | obj:dish_whites | dish_greens / dish_whites | depth 6 mm | 1 | 420 |  |
| rat_prop | high | obj:spider | rat:noodle_cook | spider_basket / noodle_cook (head) | depth 5 mm | 2 | 208,246 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 5 mm | 1 | 108 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (thighL/thighL) | depth 5 mm | 1 | 466 |  |
| held_vs_surface | high | obj:egg_bowl | obj:wok | egg_bowl / prop_wok_merged | depth 5 mm | 1 | 386 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:porter_a | prop_scallion_dishes_merged / porter_a (footR) | depth 5 mm | 1 | 4 |  |
| rat_prop | high | obj:noodles | rat:taster | dyn_noodles_cooked_merged / taster (tail_02) | depth 5 mm | 1 | 434 |  |
| rat_prop | high | obj:ladle | rat:cracker_2 | dyn_ladle_merged / cracker_2 (spine_01) | depth 5 mm | 1 | 512 |  |
| rat_prop | high | obj:compost | rat:porter_b | compost_bowl / porter_b (tail_11) | depth 5 mm | 2 | 410-412 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged / scorer (forearmR) | depth 5 mm | 1 | 102 |  |
| rat_prop | high | obj:recipe_card | rat:peeler_1 | recipe_card / peeler_1 (handL) | depth 5 mm | 1 | 140 |  |
| prop_prop | high | obj:colander | obj:noodle_clump_1 | colander_body / dyn_noodles_cooked_merged | depth 5 mm | 1 | 442 |  |
| needle:rat_rat | high | rat:seasoner | rat:taster | seasoner / taster (shinR/tail_08) | depth 5 mm | 1 | 324 |  |
| rat_rat | high | rat:chef | rat:chopper | chef / chopper (thighR/hips) | depth 5 mm | 2 | 218,410 |  |
| held_vs_surface | high | obj:bowl_1 | obj:spider | bowl_1 / dyn_spider_merged | depth 5 mm | 1 | 206 |  |
| rat_prop | high | prop:prop_scallion_board | rat:porter_a | scallion_board / porter_a (tail_07) | depth 5 mm | 1 | 418 |  |
| held_vs_surface | high | obj:spider | obj:tomato_1 | dyn_spider_merged / tom_blanched_skin | depth 5 mm | 1 | 206 |  |
| rat_prop | high | obj:spider | rat:cracker_2 | dyn_spider_merged / cracker_2 (forearmR) | depth 4 mm | 1 | 280 |  |
| rat_prop | high | obj:egg_bowl | rat:whisker | egg_bowl / whisker (head) | depth 4 mm | 1 | 398 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged / prop_pot_merged | depth 4 mm | 1 | 400 |  |
| held_vs_surface | high | obj:chopsticks | obj:egg_2 | dyn_chopsticks_a / egg_whole | depth 4 mm | 1 | 116 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_2 | cracker_2 / peeler_2 (head/shinR) | depth 4 mm | 1 | 596 |  |
| rat_prop | high | obj:compost | rat:porter_a | compost_bowl / porter_a (tail_14) | depth 4 mm | 1 | 34 |  |
| rat_prop | high | obj:long_chopsticks | rat:porter_b | dyn_chopsticks_a / porter_b (tail_04) | depth 4 mm | 1 | 52 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_2 | prop_ice_bath_merged / tom_blanched_skin | depth 4 mm | 1 | 256 |  |
| held_vs_surface | high | kitchen | obj:knife | kitchen_counter_2 / dyn_knife_merged | depth 4 mm | 1 | 332 |  |
| rat_prop | high | obj:plate_egg | rat:chef | plate_egg / chef (thighL) | depth 4 mm | 1 | 414 |  |
| rat_prop | high | obj:scallions | rat:chef | scal_whole_leaves / chef (hips) | depth 4 mm | 1 | 74 |  |
| no_support | high | rat:blancher |  |  |  | 10 | 190,228,240,266,586,590-592,600,604-606 |  |
| no_support | high | rat:porter_a |  |  |  | 7 | 328,584-594 |  |
| no_support | high | rat:whisker |  |  |  | 3 | 600-604 |  |
| no_support | high | rat:scorer |  |  |  | 2 | 222-224 |  |
| no_support | high | rat:porter_b |  |  |  | 1 | 60 |  |
| obj_no_support | high | obj:scallions |  |  |  | 1 | 80 |  |
| no_support | high | rat:peeler_1 |  |  |  | 1 | 148 |  |
| rat_stacked | high | rat:taster | rat:whisker |  | dist 0.0309 m | 1 | 390 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:blancher | props_dressing_merged / blancher (spine_01) | depth 50 mm | 69 | 0,166-168,178,196,206,216,234,244,254,27… |  |
| prop_prop | verify | obj:tomato_1 | prop:props_dressing_merged | tom_scored_skin / props_dressing_merged | depth 50 mm | 52 | 0-84,154-168,196 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:chopper | props_dressing_merged / chopper (forearmL) | depth 50 mm | 134 | 122,128,134,148-200,204,218,222-230,328,… |  |
| prop_prop | verify | obj:bowl_1 | prop:props_dressing_merged | bowl_1 / props_dressing_merged | depth 31 mm | 75 | 570-718 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:seasoner | props_dressing_merged / seasoner (ear_01L) | depth 28 mm | 255 | 0-186,190,210,226-452,458,468,472-556 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:porter_a | props_dressing_merged / porter_a (ear_01R) | depth 50 mm | 25 | 8-14,20-22,26-32,46,58,330-338,378,384-3… |  |
| prop_prop | verify | obj:tomato_2 | prop:props_dressing_merged | tom_whole_skin / props_dressing_merged | depth 24 mm | 46 | 0-88,234 |  |
| static_prop_prop | high | kitchen | prop:props_dressing_merged | kitchen_room_3 / props_dressing_merged | depth 20 mm | 5 | 0 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:porter_b | props_dressing_merged / porter_b (upper_armL) | depth 50 mm | 16 | 20,48,54-56,60,82,338,382,396,412,416,42… |  |
| needle:rat_prop | verify | prop:props_dressing_merged | rat:plater | props_dressing_merged / plater (ear_01R) | depth 35 mm | 16 | 342-348,356-364,368-378,382 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:taster | props_dressing_merged / taster (spine_01) | depth 21 mm | 103 | 372-380,388,410,486-554,598-718 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:whisker | props_dressing_merged / whisker (ear_01L) | depth 34 mm | 11 | 384-390,398,456,464,584,596-598,606 |  |
| held_vs_surface | verify | obj:pot | prop:props_dressing_merged | prop_pot_merged / props_dressing_merged | depth 50 mm | 9 | 26-28,34,48-50,388,392-394,406 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:plater | props_dressing_merged / plater (shoulderR) | depth 50 mm | 8 | 430,468,478,488,508,532,552,558 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:peeler_2 | props_dressing_merged / peeler_2 (forearmL) | depth 47 mm | 7 | 130,136,150-154,320,324 |  |
| held_vs_surface | verify | obj:tomato_2 | prop:props_dressing_merged | tom_scored_skin / props_dressing_merged | depth 34 mm | 2 | 148,250 |  |
| held_vs_surface | verify | obj:bowl_2 | prop:props_dressing_merged | bowl_2 / props_dressing_merged | depth 40 mm | 1 | 596 |  |
| prop_prop | verify | obj:tomato_3 | prop:props_dressing_merged | tom_whole_skin / props_dressing_merged | depth 17 mm | 102 | 0-92,98-204,272 |  |
| held_vs_surface | verify | obj:tomato_1 | prop:props_dressing_merged | tom_scored_skin / props_dressing_merged | depth 33 mm | 1 | 152 |  |
| needle:rat_prop | verify | prop:props_dressing_merged | rat:seasoner | props_dressing_merged / seasoner (ear_01L) | depth 28 mm | 12 | 324-326,330-336,340,372-380 |  |
| prop_prop | verify | obj:egg_1 | prop:props_dressing_merged | egg_whole / props_dressing_merged | depth 18 mm | 38 | 0-70,602-604 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:noodle_cook | props_dressing_merged / noodle_cook (tail_08) | depth 14 mm | 92 | 344-346,376-554 |  |
| held_vs_surface | verify | obj:egg_bowl | prop:props_dressing_merged | egg_bowl / props_dressing_merged | depth 29 mm | 4 | 374-378,390 |  |
| held_vs_surface | verify | obj:scallions | prop:props_dressing_merged | scal_whole_leaves / props_dressing_merged | depth 29 mm | 3 | 74-76,82 |  |
| prop_prop | verify | obj:egg_2 | prop:props_dressing_merged | egg_whole / props_dressing_merged | depth 18 mm | 37 | 0-70,602 |  |
| prop_prop | verify | obj:egg_4 | prop:props_dressing_merged | egg_whole / props_dressing_merged | depth 18 mm | 37 | 0-70,602 |  |
| held_vs_surface | verify | obj:colander | prop:props_dressing_merged | colander_body / props_dressing_merged | depth 29 mm | 1 | 432 |  |
| needle:rat_prop | verify | kitchen | rat:porter_b | kitchen_wall_5 / porter_b (tail_14) | depth 27 mm | 8 | 324,342,348,356,360,368-370,382 |  |
| prop_prop | verify | obj:egg_3 | prop:props_dressing_merged | egg_whole / props_dressing_merged | depth 15 mm | 37 | 0-70,602 |  |
| prop_prop | verify | obj:carton | prop:props_dressing_merged | carton / props_dressing_merged | depth 16 mm | 36 | 0-70 |  |
| prop_prop | verify | obj:scallions | prop:props_dressing_merged | scal_whole_stalks / props_dressing_merged | depth 15 mm | 36 | 0-70 |  |
| held_vs_surface | verify | obj:ladle | prop:props_dressing_merged | dyn_ladle_merged / props_dressing_merged | depth 26 mm | 1 | 508 |  |
| prop_prop | verify | obj:noodles | prop:props_dressing_merged | dyn_noodles_cooked_merged / props_dressing_merged | depth 25 mm | 2 | 392,432 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:scorer | props_dressing_merged / scorer (tail_01) | depth 24 mm | 3 | 150,220,230 |  |
| prop_prop | verify | obj:ladle | prop:props_dressing_merged | dyn_ladle_merged / props_dressing_merged | depth 7 mm | 332 | 0-496,554-718 |  |
| prop_prop | verify | obj:dish_greens | prop:props_dressing_merged | dish_greens / props_dressing_merged | depth 21 mm | 6 | 524-534 |  |
| prop_prop | verify | obj:towel | prop:props_dressing_merged | towel / props_dressing_merged | depth 6 mm | 360 | 0-718 |  |
| prop_prop | verify | obj:pot | prop:props_dressing_merged | prop_pot_merged / props_dressing_merged | depth 5 mm | 156 | 0-18,424,430-718 |  |
| prop_prop | verify | obj:plate_egg | prop:props_dressing_merged | plate_egg / props_dressing_merged | depth 4 mm | 345 | 0-398,418-452,466-718 |  |
| prop_prop | verify | obj:sugar_jar | prop:props_dressing_merged | twine_coil / props_dressing_merged | depth 4 mm | 289 | 0-368,512-718 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:peeler_1 | props_dressing_merged / peeler_1 (tail_11) | depth 19 mm | 5 | 142,148,204,240,278 |  |
| needle:rat_prop | verify | kitchen | rat:whisker | kitchen_wall_1 / whisker (tail_14) | depth 17 mm | 6 | 358-362,366,380-382 |  |
| rat_overlap | high | rat:chef | rat:sweeper |  | dist 0.0387 m | 4 | 562-568 |  |
| long_idle | high | rat:scorer |  |  | 192 s in fours_idle | 3 | 0,240,364 |  |
| long_idle | high | rat:chopper |  |  | 184 s in fours_idle | 3 | 0,234,372 |  |
| long_idle | high | rat:seasoner |  |  | 188 s in fours_idle | 3 | 0,360,474 |  |
| long_idle | high | rat:whisker |  |  | 188 s in fours_idle | 3 | 0,418,494 |  |
| needle:rat_prop | verify | prop:props_dressing_merged | rat:peeler_2 | props_dressing_merged / peeler_2 (shinR) | depth 14 mm | 10 | 324-342 |  |
| held_vs_surface | verify | obj:compost | prop:props_dressing_merged | compost_bowl / props_dressing_merged | depth 16 mm | 4 | 602-604,614-616 |  |
| long_idle | high | rat:cracker_1 |  |  | 196 s in fours_idle | 2 | 0,360 |  |
| long_idle | high | rat:cracker_2 |  |  | 196 s in fours_idle | 2 | 0,360 |  |
| long_idle | high | rat:scallion_wash |  |  | 196 s in fours_idle | 2 | 0,360 |  |
| long_idle | high | rat:scallion_cut |  |  | 80 s in fours_idle | 2 | 0,438 |  |
| long_idle | high | rat:peeler_1 |  |  | 196 s in fours_idle | 2 | 4,360 |  |
| long_idle | high | rat:peeler_2 |  |  | 196 s in fours_idle | 2 | 2,360 |  |
| rat_overlap | high | rat:blancher | rat:peeler_1 |  | dist 0.0388 m | 2 | 146,206 |  |
| long_idle | high | rat:porter_a |  |  | 250 s in idle | 2 | 76,430 |  |
| long_idle | high | rat:porter_b |  |  | 228 s in idle_breathe | 2 | 98,430 |  |
| rat_overlap | high | rat:cracker_1 | rat:whisker |  | dist 0.0386 m | 2 | 368-370 |  |
| rat_overlap | high | rat:taster | rat:sweeper |  | dist 0.0368 m | 2 | 576-578 |  |
| rat_overlap | high | rat:porter_b | rat:dryer |  | dist 0.0196 m | 1 | 20 |  |
| long_idle | high | rat:noodle_cook |  |  | 326 s in fours_idle | 1 | 0 |  |
| rat_overlap | high | rat:taster | rat:porter_a |  | dist 0.0237 m | 1 | 396 |  |
| rat_overlap | high | rat:porter_a | rat:washer |  | dist 0.0367 m | 1 | 420 |  |
| long_idle | high | rat:plater |  |  | 70 s in fours_idle | 1 | 360 |  |
| long_idle | high | rat:rope_1 |  |  | 102 s in idle_breathe | 1 | 392 |  |
| long_idle | high | rat:rope_2 |  |  | 102 s in idle | 1 | 392 |  |
| long_idle | high | rat:reader |  |  | 196 s in fours_idle | 1 | 360 |  |
| long_idle | high | rat:chef |  |  | 66 s in fours_idle | 1 | 490 |  |
| long_idle | high | rat:taster |  |  | 70 s in fours_idle | 1 | 486 |  |
| long_idle | high | rat:blancher |  |  | 196 s in fours_idle | 1 | 360 |  |
| long_idle | high | rat:washer |  |  | 196 s in fours_idle | 1 | 360 |  |
| long_idle | high | rat:dryer |  |  | 196 s in fours_idle | 1 | 360 |  |
| long_idle | high | rat:sweeper |  |  | 196 s in fours_idle | 1 | 360 |  |
| rat_overlap | high | rat:peeler_1 | rat:porter_b |  | dist 0.0293 m | 1 | 582 |  |
| rat_overlap | high | rat:chopper | rat:porter_b |  | dist 0.0073 m | 1 | 598 |  |
| needle:prop_prop | verify | obj:ladle | prop:props_dressing_merged | dyn_ladle_merged / props_dressing_merged | depth 7 mm | 31 | 324-384 |  |
| needle:prop_prop | verify | obj:towel | prop:props_dressing_merged | towel / props_dressing_merged | depth 6 mm | 31 | 324-384 |  |
| held_vs_surface | verify | kitchen | obj:ladle | kitchen_wall_1 / dyn_ladle_merged | depth 15 mm | 2 | 526,532 |  |
| held_vs_surface | verify | obj:tomato_3 | prop:props_dressing_merged | tom_blanched_skin / props_dressing_merged | depth 14 mm | 1 | 288 |  |
| needle:prop_prop | verify | obj:sugar_jar | prop:props_dressing_merged | twine_coil / props_dressing_merged | depth 4 mm | 31 | 324-384 |  |
| needle:prop_prop | verify | obj:plate_egg | prop:props_dressing_merged | plate_egg / props_dressing_merged | depth 4 mm | 31 | 324-384 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:sweeper | props_dressing_merged / sweeper (upper_armR) | depth 12 mm | 6 | 570-574,578-580,606 |  |
| needle:rat_prop | verify | prop:props_dressing_merged | rat:chopper | props_dressing_merged / chopper (footL) | depth 8 mm | 12 | 342-346,360-370,380-384 |  |
| held_vs_surface | verify | obj:sugar_jar | prop:props_dressing_merged | sugar_contents / props_dressing_merged | depth 10 mm | 1 | 372 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:cracker_1 | props_dressing_merged / cracker_1 (tail_13) | depth 9 mm | 3 | 132,182,224 |  |
| held_vs_surface | verify | obj:oil_dish | prop:props_dressing_merged | oil_dish / props_dressing_merged | depth 8 mm | 2 | 370,378 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:cracker_2 | props_dressing_merged / cracker_2 (tail_01) | depth 7 mm | 3 | 106,132,158 |  |
| held_vs_surface | verify | obj:wok_spoon | prop:props_dressing_merged | spoon / props_dressing_merged | depth 8 mm | 1 | 470 |  |
| prop_prop | verify | obj:plating_spider | prop:props_dressing_merged | spider_basket / props_dressing_merged | depth 5 mm | 9 | 334-350 |  |
| held_vs_surface | verify | obj:noodles | prop:props_dressing_merged | noodles / props_dressing_merged | depth 6 mm | 1 | 346 |  |
| zfight_hint | high | kitchen | kitchen | fridge_interior_1 / kitchen_room_9 |  | 13 | undefined |  |
| visible_template | high | prop:dyn_scallion_bunch |  | scal_whole_band |  | 5 | undefined |  |
| visible_template | high | prop:dyn_tomato |  | tom_whole_calyx |  | 4 | undefined |  |
| visible_template | high | prop:dyn_chopsticks_long |  | dyn_chopsticks_long_a |  | 3 | undefined |  |
| visible_template | high | prop:dyn_chopsticks |  | dyn_chopsticks_a |  | 2 | undefined |  |
| visible_template | high | prop:dyn_spider |  | spider_basket |  | 2 | undefined |  |
| zfight_hint | high | kitchen | prop:prop_serving_plate | kitchen_counter_2 / prop_serving_plate_merged |  | 1 | undefined |  |
| visible_template | high | prop:dyn_recipe_card |  | recipe_card |  | 1 | undefined |  |
| visible_template | high | prop:dyn_egg |  | egg_whole |  | 1 | undefined |  |
| visible_template | high | prop:dyn_egg_shell_a |  | dyn_egg_shell_a_merged |  | 1 | undefined |  |
| visible_template | high | prop:dyn_egg_shell_b |  | dyn_egg_shell_b_merged |  | 1 | undefined |  |
| visible_template | high | prop:dyn_fridge_cord |  | dyn_fridge_cord_merged |  | 1 | undefined |  |
| visible_template | high | prop:dyn_knife |  | dyn_knife_merged |  | 1 | undefined |  |
| visible_template | high | prop:dyn_ladle |  | dyn_ladle_merged |  | 1 | undefined |  |
| visible_template | high | prop:dyn_noodle_bundle |  | dyn_noodle_bundle_merged |  | 1 | undefined |  |
| visible_template | high | prop:dyn_noodles_cooked |  | dyn_noodles_cooked_merged |  | 1 | undefined |  |
| visible_template | high | prop:dyn_pastry_brush |  | dyn_pastry_brush_merged |  | 1 | undefined |  |
| visible_template | high | prop:dyn_scallion_greens |  | scallion_green_pile |  | 1 | undefined |  |
| visible_template | high | prop:dyn_scallion_whites |  | scallion_white_pile |  | 1 | undefined |  |
| visible_template | high | prop:dyn_scrambled_egg |  | scrambled_egg |  | 1 | undefined |  |
| visible_template | high | prop:dyn_sponge |  | dyn_sponge_merged |  | 1 | undefined |  |
| visible_template | high | prop:dyn_spoon |  | spoon |  | 1 | undefined |  |
| visible_template | high | prop:dyn_tea_towel_wad |  | tea_towel_wad |  | 1 | undefined |  |
| visible_template | high | prop:dyn_tomato_skin |  | dyn_tomato_skin_merged |  | 1 | undefined |  |
| visible_template | high | prop:dyn_tomato_wedge |  | dyn_tomato_wedge_merged |  | 1 | undefined |  |
