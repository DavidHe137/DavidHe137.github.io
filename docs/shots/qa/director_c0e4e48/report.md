# QA audit: director_c0e4e48

- commit: `c0e4e48 HEAD`, quality=low, every 2 s over 0-535 s, cams default,counter; runtime 978 s
- **FAIL**: 726 open issue groups (rat_prop 196, prop_prop 81, rat_float 17, poke:prop_prop 27, rat_rat 54, needle:rat_float 3, needle:prop_prop 30, poke:rat_prop 51, needle:rat_prop 34, needle:held_vs_surface 1, poke:rat_float 2, held_vs_holder 40, held_vs_surface 84, poke:rat_rat 7, poke:rat_sunk 3, rat_sunk 22, obj_float 2, poke:held_vs_surface 12, poke:held_vs_holder 7, needle:rat_rat 5, needle:held_vs_holder 1, obj_no_support 4, no_support 5, rat_stacked 1, poke:no_support 1, static_prop_prop 1, rat_overlap 10, zfight_hint 2, visible_template 23); 0 allowlisted
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=240, 65 samples through the break (issues tagged scenario); pokes cracker_2x1@141 platerx1@136 scallion_washx1@146 porter_bx1@45 porter_ax1@151 scorerx1@158 cracker_1x4@169
- budget (§25a, default quality = low, 1280x800, default cam): **34.39 MB** transferred (uncompressed local server; limit 5), **362** draw calls (150), **104** programs (30), **1082842** triangles (300k) → FAIL: transfer 34.39 MB > 5; draw calls 362 > 150; programs 104 > 30; triangles 1082842 > 300k
  - load: [load] ms since kitchen start {"kitchen":451,"environment":555,"sky+rain+reflection":1067,"posters":1492,"props":14109,"rats":16391,"fx":16404,"dance":16515,"firstFrames":69114}
  - biggest: rat_anims.glb 6.61, kitchen.glb 6.39, skyline.glb 5.66, props.glb 3.97, rat_dances.glb 1.95, kitchen_window_reflection.hdr 1.59, kitchen_probe.hdr 1.54, cdgs.png 1.5
- contact sheets: [default 0-152](sheet_default_01.jpg) · [default 160-312](sheet_default_02.jpg) · [default 320-472](sheet_default_03.jpg) · [default 480-528](sheet_default_04.jpg) · [counter 0-152](sheet_counter_01.jpg) · [counter 160-312](sheet_counter_02.jpg) · [counter 320-472](sheet_counter_03.jpg) · [counter 480-528](sheet_counter_04.jpg)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| rat_prop | high | kitchen | rat:seasoner | kitchen_counter_2 / seasoner (tail_14) | depth 44 mm | 167 | 0-134,138,144-146,154,158-166,170-174,18… | [img](issues/01_rat_prop_kitchen_rat-seasoner.jpg) |
| rat_prop | high | kitchen | rat:blancher | kitchen_counter_2 / blancher (tail_13) | depth 42 mm | 195 | 0,6,12-18,26-28,34-50,56-60,90,108-114,1… | [img](issues/02_rat_prop_kitchen_rat-blancher.jpg) |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_counter_2 / noodle_cook (tail_10) | depth 41 mm | 138 | 0-2,10,16,30,34,38-236,242,470-494,500-5… | [img](issues/03_rat_prop_kitchen_rat-noodle_cook.jpg) |
| rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (head) | depth 50 mm | 124 | 0-2,6-8,14-18,22-56,62-84,90-92,98-100,1… | [img](issues/04_rat_prop_obj-bowl_2_rat-plater.jpg) |
| prop_prop | high | obj:bowl_2 | prop:prop_bowls | bowl_2 / prop_bowls_merged | depth 50 mm | 140 | 0-242,500-534 | [img](issues/05_prop_prop_obj-bowl_2_prop-prop_bowls.jpg) |
| prop_prop | high | obj:bowl_2 | obj:ladle | bowl_2 / dyn_ladle_merged | depth 48 mm | 140 | 0-242,500-534 | [img](issues/06_prop_prop_obj-bowl_2_obj-ladle.jpg) |
| prop_prop | high | kitchen | obj:bowl_3 | kitchen_room_8 / bowl_3 | depth 40 mm | 141 | 0-250,506-534 | [img](issues/07_prop_prop_kitchen_obj-bowl_3.jpg) |
| rat_prop | high | kitchen | rat:taster | kitchen_counter_2 / taster (tail_11) | depth 43 mm | 97 | 4,8,16,38,46-48,54,60-62,76-80,88,98,120… | [img](issues/08_rat_prop_kitchen_rat-taster.jpg) |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_room_8 / peeler_1 (thighL) | depth 50 mm | 129 | 4-6,12-14,20,26-28,34-36,42-44,56,60-68,… | [img](issues/09_rat_prop_kitchen_rat-peeler_1.jpg) |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter_2 / chopper (tail_10) | depth 44 mm | 133 | 4,10-16,20,24-26,34-36,40-42,46-48,54-72… | [img](issues/10_rat_prop_kitchen_rat-chopper.jpg) |
| rat_prop | high | kitchen | rat:plater | kitchen_counter_2 / plater (tail_10) | depth 43 mm | 119 | 4,10-12,18-20,24,28,34-36,48-50,58-60,70… | [img](issues/11_rat_prop_kitchen_rat-plater.jpg) |
| rat_prop | high | kitchen | rat:porter_a | kitchen_room_8 / porter_a (thighL) | depth 50 mm | 83 | 6-12,22-24,30,34-36,42,48-50,54-58,62-64… | [img](issues/12_rat_prop_kitchen_rat-porter_a.jpg) |
| rat_prop | high | kitchen | rat:porter_b | kitchen_room_8 / porter_b (thighL) | depth 50 mm | 50 | 6-12,16,242,252-256,260-262,268-270,276,… | [img](issues/13_rat_prop_kitchen_rat-porter_b.jpg) |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter_2 / cracker_1 (tail_14) | depth 44 mm | 105 | 8-12,18-20,28,32,44-46,50,56-58,68-70,74… | [img](issues/14_rat_prop_kitchen_rat-cracker_1.jpg) |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter_2 / cracker_2 (tail_11) | depth 43 mm | 97 | 8-12,18-20,30-32,44-50,54,58,68-70,76,80… | [img](issues/15_rat_prop_kitchen_rat-cracker_2.jpg) |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets_4 / tom_scored_skin | depth 32 mm | 130 | 156,186-188,282-534 | [img](issues/16_prop_prop_kitchen_obj-tomato_3.jpg) |
| prop_prop | high | kitchen | obj:spider | kitchen_cabinets_4 / dyn_spider_merged | depth 32 mm | 219 | 0-82,114,156,186-534 | [img](issues/17_prop_prop_kitchen_obj-spider.jpg) |
| rat_prop | high | kitchen | rat:scorer | kitchen_counter_2 / scorer (tail_10) | depth 32 mm | 126 | 10,20,34-36,40-42,46-48,54-64,68-70,76,8… | [img](issues/18_rat_prop_kitchen_rat-scorer.jpg) |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter_2 / peeler_2 (tail_08) | depth 29 mm | 121 | 4-6,10-12,18-20,26-28,32-36,42-44,56-58,… | [img](issues/19_rat_prop_kitchen_rat-peeler_2.jpg) |
| rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets_21 | gap 167 mm | 35 | 10,32,52-54,58-80,96-104,130-138,158,164… | [img](issues/20_rat_float_rat-blancher_kitchen.jpg) |
| poke:prop_prop | high | obj:bowl_2 | prop:prop_bowls | bowl_2 / prop_bowls_merged | depth 50 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… | [img](issues/21_poke:prop_prop_obj-bowl_2_prop-prop_bowls.jpg) |
| poke:prop_prop | high | obj:bowl_2 | obj:ladle | bowl_2 / dyn_ladle_merged | depth 48 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… | [img](issues/22_poke:prop_prop_obj-bowl_2_obj-ladle.jpg) |
| poke:prop_prop | high | kitchen | obj:bowl_3 | kitchen_room_8 / bowl_3 | depth 40 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… | [img](issues/23_poke:prop_prop_kitchen_obj-bowl_3.jpg) |
| prop_prop | high | obj:bowl_1 | obj:pot | bowl_1 / prop_pot_merged | depth 49 mm | 33 | 470-534 | [img](issues/24_prop_prop_obj-bowl_1_obj-pot.jpg) |
| rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (tail_14/hips) | depth 28 mm | 79 | 8-10,16-24,30-32,38-40,48-50,54,90,146,2… | [img](issues/25_rat_rat_rat-peeler_1_rat-peeler_2.jpg) |
| rat_prop | high | kitchen | rat:chef | kitchen_counter_2 / chef (tail_14) | depth 44 mm | 31 | 302,368-370,376-390,396,400,406-410,416-… | [img](issues/26_rat_prop_kitchen_rat-chef.jpg) |
| needle:rat_float | high | rat:porter_b | kitchen |  / kitchen_counter_2 | gap 76 mm | 31 | 240-300 | [img](issues/27_needle:rat_float_rat-porter_b_kitchen.jpg) |
| needle:prop_prop | high | obj:bowl_2 | prop:prop_bowls | bowl_2 / prop_bowls_merged | depth 50 mm | 31 | 240-300 | [img](issues/28_needle:prop_prop_obj-bowl_2_prop-prop_bowls.jpg) |
| needle:prop_prop | high | obj:bowl_2 | obj:ladle | bowl_2 / dyn_ladle_merged | depth 48 mm | 31 | 240-300 | [img](issues/29_needle:prop_prop_obj-bowl_2_obj-ladle.jpg) |
| needle:prop_prop | high | kitchen | obj:bowl_3 | kitchen_room_8 / bowl_3 | depth 40 mm | 31 | 240-300 | [img](issues/30_needle:prop_prop_kitchen_obj-bowl_3.jpg) |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (hips) | depth 26 mm | 64 | 100-108,112-122,128-140,144-146,152-154,… |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (forearmR) | depth 25 mm | 150 | 0,6,12-20,24-36,40-44,50-52,58,64-74,82-… |  |
| poke:rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (ear_01L) | depth 37 mm | 25 | 45.4-48.5,138.5-152,154.5,169.4-172.4,17… |  |
| needle:prop_prop | high | kitchen | obj:spider | kitchen_cabinets_4 / spider_basket | depth 31 mm | 31 | 240-300 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (hips/neck) | depth 25 mm | 51 | 26,42,60,66-68,72,92,98,118,124,128,132-… |  |
| rat_rat | high | rat:blancher | rat:seasoner | blancher / seasoner (ear_01R/hips) | depth 26 mm | 46 | 0,12-18,114-116,202,206-208,214,220-222,… |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_quartered_1_1 / tom_whole_skin | depth 24 mm | 129 | 0-2,282-534 |  |
| needle:rat_float | high | rat:seasoner | kitchen |  / kitchen_cabinets_4 | gap 35 mm | 22 | 258-300 |  |
| needle:rat_float | high | rat:porter_a | kitchen |  / kitchen_cabinets_4 | gap 35 mm | 22 | 258-300 |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_counter_2 / seasoner (tail_11) | depth 44 mm | 22 | 45.4-48.5,138.5,143.5-146.4,148.5,154.5,… |  |
| prop_prop | high | kitchen | obj:egg_3 | kitchen_room_8 / egg_whole | depth 49 mm | 21 | 20,102,498-534 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_3 | tom_quartered_0_2 / tom_whole_skin | depth 24 mm | 127 | 282-534 |  |
| prop_prop | high | kitchen | obj:egg_4 | kitchen_room_8 / egg_whole | depth 50 mm | 20 | 20,498-534 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 23 mm | 134 | 0-2,120,260-266,282-534 |  |
| needle:rat_prop | high | kitchen | rat:plater | kitchen_room_8 / plater (tail_14) | depth 50 mm | 19 | 242,246-258,264-272,280-286,296-298 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_room_8 / porter_a (spine_01) | depth 50 mm | 19 | 47.5-48.5,138.5-142,147-148.5,153.5-154.… |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_counter_2 / blancher (tail_13) | depth 42 mm | 19 | 45.4-48.5,142-154.5,159-161.5,175.5 |  |
| rat_rat | high | rat:seasoner | rat:taster | seasoner / taster (tail_10/spine_02) | depth 23 mm | 62 | 0,12-18,24-32,36,42,50-52,64-68,86-88,94… |  |
| poke:rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter_2 / cracker_1 (tail_13) | depth 43 mm | 17 | 45.4-46,136.4-139.5,144.5-147,151.4,153.… |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (hips) | depth 28 mm | 33 | 280-288,296,342,374,394-396,400,408,414,… |  |
| prop_prop | high | obj:egg_1 | obj:egg_3 | egg_whole / egg_whole | depth 22 mm | 212 | 0-28,104-496 |  |
| prop_prop | high | obj:egg_2 | obj:egg_4 | egg_whole / egg_whole | depth 22 mm | 211 | 0-52,130-496 |  |
| rat_prop | high | obj:bowl_1 | rat:blancher | bowl_1 / blancher (thighR) | depth 50 mm | 15 | 82-88,92-94,118-122,128,152-158,162 |  |
| prop_prop | high | obj:egg_2 | obj:skins_1 | egg_whole / dyn_tomato_skin_merged | depth 22 mm | 140 | 216-494 |  |
| needle:held_vs_surface | high | kitchen | obj:knife | kitchen_counter_2 / dyn_knife_merged | depth 28 mm | 31 | 240-300 |  |
| poke:rat_prop | high | kitchen | rat:plater | kitchen_counter_2 / plater (tail_09) | depth 42 mm | 13 | 47.5,139.5-143.5,149.5-152,158.4-161.5,1… |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter_2 / cracker_2 (tail_14) | depth 43 mm | 12 | 45.4-46,48.5,141.4-142,147,153.5,159,172… |  |
| poke:rat_prop | high | kitchen | rat:chopper | kitchen_counter_2 / chopper (tail_14) | depth 42 mm | 12 | 45.4-48.5,139.5-142,148.5-149.5,154.5,15… |  |
| poke:rat_float | high | rat:blancher | kitchen |  / kitchen_counter_2 | gap 140 mm | 12 | 136.4-139.5,169.4-173 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (tail_13) | depth 40 mm | 11 | 260-262,272-278,288-294,300 |  |
| rat_rat | high | rat:chopper | rat:taster | chopper / taster (hips/tail_10) | depth 32 mm | 15 | 66,72,284-288,344-354,358-362,466 |  |
| prop_prop | high | obj:egg_2 | obj:skins_2 | egg_whole / dyn_tomato_skin_merged | depth 20 mm | 140 | 216-494 |  |
| rat_float | high | rat:porter_b | kitchen |  / kitchen_room_8 | gap 261 mm | 9 | 6-14,236,240,276,466 |  |
| rat_float | high | rat:taster | kitchen |  / kitchen_counter_2 | gap 67 mm | 9 | 292-294,308-320 |  |
| prop_prop | high | obj:egg_bowl | obj:plating_spider | egg_bowl / spider_basket | depth 20 mm | 119 | 0-234,276 |  |
| rat_prop | high | obj:plating_spider | rat:cracker_1 | spider_basket / cracker_1 (head) | depth 25 mm | 32 | 42,46,68,92,98,136-150,154-156,162,168,4… |  |
| rat_float | high | rat:porter_a | kitchen |  / kitchen_room_8 | gap 261 mm | 7 | 8-12,276,290,312,508 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (upper_armR) | depth 45 mm | 7 | 242-244,250,274-278,304 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (ear_01L) | depth 50 mm | 7 | 244-246,490-498 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets_4 / dyn_spider_merged | depth 32 mm | 10 | 90-92,108,126,142-146,150,158,178 |  |
| poke:rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter_2 / peeler_1 (tail_07) | depth 29 mm | 18 | 45.4,137-144.5,147-148.5,151.4-152,171-1… |  |
| held_vs_surface | high | kitchen | obj:wok_spoon | kitchen_counter_2 / spoon | depth 42 mm | 6 | 306,376,384-390 |  |
| rat_float | high | rat:plater | kitchen |  / fridge_interior_1 | gap 125 mm | 6 | 328,332,408,416,450-452 |  |
| prop_prop | high | obj:brush | prop:prop_board | brush / prop_board_merged | depth 19 mm | 268 | 0-534 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (hips/head) | depth 28 mm | 23 | 136.4-146.4,148.5-152,154.5,158.4,160.5-… |  |
| rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter_8 | gap 374 mm | 5 | 30-38 |  |
| rat_float | high | rat:peeler_1 | kitchen |  / fridge_interior_1 | gap 194 mm | 5 | 68,76,124,158,192 |  |
| held_vs_surface | high | kitchen | obj:bowl_3 | kitchen_cabinets_4 / bowl_3 | depth 50 mm | 5 | 488,494,500-504 |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_cabinets_4 / dyn_spider_merged | depth 31 mm | 12 | 236,250-256,260-268,272,338 |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_cabinets_4 | gap 120 mm | 4 | 28,238,464-466 |  |
| rat_float | high | rat:peeler_2 | kitchen |  / kitchen_cabinets_4 | gap 38 mm | 4 | 70,74,198,232 |  |
| rat_float | high | rat:chopper | kitchen |  / kitchen_cabinets_4 | gap 81 mm | 4 | 88-92,500 |  |
| poke:rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets_13 | depth 35 mm | 4 | 143.5,146.4,152,161.5 |  |
| poke:rat_prop | high | obj:bowl_1 | rat:blancher | bowl_1 / blancher (shinR) | depth 39 mm | 4 | 152-154.5,161.5 |  |
| rat_prop | high | obj:tasting_spoon | rat:seasoner | tasting_spoon / seasoner (head) | depth 18 mm | 91 | 12-18,34-36,54,60-62,68-70,172-178,186-1… |  |
| rat_prop | high | obj:ladle | rat:plater | dyn_ladle_merged / plater (head) | depth 19 mm | 47 | 0-2,6-8,16-18,22-24,34,42,48-52,68-70,80… |  |
| rat_float | high | rat:porter_b | prop:props_dressing_merged |  / props_dressing_merged | gap 52 mm | 3 | 18,308,316 |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_counter_2 / scal_whole_leaves | depth 40 mm | 3 | 20-24 |  |
| rat_float | high | rat:scorer | kitchen |  / kitchen_counter_2 | gap 90 mm | 3 | 72,88,96 |  |
| rat_prop | high | obj:bowl_2 | rat:taster | bowl_2 / taster (finger_4_02L) | depth 42 mm | 3 | 466-468,486 |  |
| rat_prop | high | prop:prop_bowls | rat:plater | prop_bowls_merged / plater (head) | depth 18 mm | 126 | 0-2,6-8,14-18,22-56,62-84,90-92,98-100,1… |  |
| prop_prop | high | obj:egg_1 | obj:egg_4 | egg_whole / egg_whole | depth 18 mm | 199 | 0-28,130-496 |  |
| prop_prop | high | obj:egg_3 | obj:skins_1 | egg_whole / dyn_tomato_skin_merged | depth 18 mm | 140 | 216-494 |  |
| rat_sunk | high | rat:blancher | prop:props_dressing_merged |  / props_dressing_merged | depth 55 mm | 2 | 24,146 |  |
| rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged | depth 46 mm | 2 | 110,160 |  |
| rat_sunk | high | rat:peeler_2 | prop:prop_board |  / prop_board_merged | depth 38 mm | 2 | 158,192 |  |
| rat_float | high | rat:chef | kitchen |  / kitchen_counter_2 | gap 67 mm | 2 | 286,392 |  |
| held_vs_holder | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (upper_armL) | depth 45 mm | 2 | 488,494 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (head) | depth 26 mm | 24 | 292-298,306-308,314-318,324-328,334,340-… |  |
| rat_sunk | high | rat:chopper | prop:prop_board |  / prop_board_merged | depth 38 mm | 1 | 2 |  |
| rat_float | high | rat:blancher | prop:props_dressing_merged |  / props_dressing_merged | gap 49 mm | 1 | 8 |  |
| rat_sunk | high | rat:scorer | prop:prop_board |  / prop_board_merged | depth 38 mm | 1 | 12 |  |
| held_vs_surface | high | kitchen | obj:carton | kitchen_room_8 / carton | depth 50 mm | 1 | 20 |  |
| rat_sunk | high | rat:chopper | obj:tomato_1 |  / tom_scored_skin | depth 50 mm | 1 | 52 |  |
| rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets_13 | depth 35 mm | 1 | 152 |  |
| rat_float | high | rat:peeler_1 | obj:sugar_jar |  / sugar_contents | gap 52 mm | 1 | 194 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (ear_01L) | depth 50 mm | 1 | 234 |  |
| rat_sunk | high | rat:porter_a | prop:props_dressing_merged |  / props_dressing_merged | depth 56 mm | 1 | 282 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (shinR) | depth 47 mm | 1 | 298 |  |
| rat_float | high | rat:porter_b | obj:compost |  / compost_contents | gap 65 mm | 1 | 306 |  |
| held_vs_surface | high | obj:bowl_2 | obj:colander | bowl_2 / prop_colander_merged | depth 47 mm | 1 | 358 |  |
| rat_sunk | high | rat:chef | prop:props_dressing_merged |  / props_dressing_merged | depth 54 mm | 1 | 396 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_2 | bowl_1 / cracker_2 (head) | depth 35 mm | 1 | 464 |  |
| rat_prop | high | obj:bowl_1 | rat:chopper | bowl_1 / chopper (thighL) | depth 42 mm | 1 | 466 |  |
| rat_prop | high | obj:bowl_1 | rat:chef | bowl_1 / chef (spine_01) | depth 50 mm | 1 | 468 |  |
| rat_sunk | high | rat:scallion_wash | obj:carton |  | depth 35 mm | 1 | 476 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_1 | bowl_2 / peeler_1 (shinR) | depth 41 mm | 1 | 480 |  |
| held_vs_surface | high | obj:bowl_3 | obj:carton | bowl_3 / carton | depth 46 mm | 1 | 488 |  |
| held_vs_surface | high | obj:bowl_2 | obj:plating_spider | bowl_2 / dyn_spider_merged | depth 38 mm | 1 | 488 |  |
| held_vs_surface | high | obj:bowl_3 | prop:prop_bowls | bowl_3 / prop_bowls_merged | depth 37 mm | 1 | 504 |  |
| poke:rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged | depth 40 mm | 1 | 144.5 |  |
| poke:rat_float | high | rat:peeler_1 | kitchen |  / kitchen_cabinets_8 | gap 80 mm | 1 | 159 |  |
| poke:prop_prop | high | kitchen | obj:spider | kitchen_cabinets_4 / dyn_spider_merged | depth 32 mm | 5 | 45.4-48.5,148.5 |  |
| obj_float | high | obj:tomato_1 |  |  | gap 32 mm | 6 | 74-84 |  |
| held_vs_surface | high | obj:ladle | prop:prop_egg_carton | dyn_ladle_merged / carton_lid | depth 33 mm | 3 | 412,428,446 |  |
| poke:held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets_4 / dyn_spider_merged | depth 32 mm | 5 | 142-143.5,146.4,153.5,160.5 |  |
| prop_prop | high | kitchen | obj:compost | kitchen_counter_1 / compost_bowl | depth 17 mm | 253 | 0-482,514-534 |  |
| rat_sunk | high | rat:plater | obj:bowl_2 |  / fill | depth 33 mm | 1 | 458 |  |
| rat_sunk | high | rat:chef | obj:bowl_1 |  / fill | depth 33 mm | 1 | 468 |  |
| poke:prop_prop | high | obj:egg_2 | obj:egg_4 | egg_whole / egg_whole | depth 22 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… |  |
| prop_prop | high | kitchen | obj:tomato_1 | kitchen_cabinets_4 / tom_blanched_skin | depth 32 mm | 2 | 90,114 |  |
| rat_sunk | high | rat:chopper | obj:bowl_1 |  | depth 32 mm | 1 | 466 |  |
| poke:prop_prop | high | kitchen | obj:tomato_2 | kitchen_cabinets_4 / tom_blanched_skin | depth 32 mm | 1 | 148.5 |  |
| prop_prop | high | obj:egg_1 | obj:skins_1 | egg_cracked / dyn_tomato_skin_merged | depth 16 mm | 140 | 216-494 |  |
| prop_prop | high | obj:egg_2 | obj:skins_3 | egg_whole / dyn_tomato_skin_merged | depth 16 mm | 140 | 216-494 |  |
| poke:rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter_2 / peeler_2 (tail_07) | depth 28 mm | 14 | 136.4-137,141.4-143.5,146.4-149.5,153.5-… |  |
| rat_prop | high | obj:dish_whites | rat:taster | dish_whites / taster (hips) | depth 29 mm | 9 | 346-362 |  |
| poke:rat_prop | high | kitchen | rat:scorer | kitchen_counter_2 / scorer (tail_07) | depth 26 mm | 19 | 45.4-48.5,139.5-143.5,148.5,152,158.4-16… |  |
| needle:prop_prop | high | obj:egg_2 | obj:skins_1 | egg_whole / dyn_tomato_skin_merged | depth 22 mm | 31 | 240-300 |  |
| prop_prop | high | kitchen | obj:bowl_1 | kitchen_cabinets_13 / bowl_1 | depth 15 mm | 117 | 0-232 |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (spine_01/head) | depth 27 mm | 13 | 2-12,518-526,530-532 |  |
| prop_prop | high | obj:egg_1 | obj:skins_2 | egg_cracked / dyn_tomato_skin_merged | depth 15 mm | 140 | 216-494 |  |
| rat_sunk | high | rat:peeler_1 | obj:egg_bowl |  / egg_bowl | depth 31 mm | 1 | 116 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 26 mm | 14 | 146-150,154,180-184,188,216-218,222-224,… |  |
| prop_prop | high | obj:egg_3 | obj:skins_2 | egg_whole / dyn_tomato_skin_merged | depth 14 mm | 140 | 216-494 |  |
| poke:prop_prop | high | obj:egg_bowl | obj:plating_spider | egg_bowl / spider_basket | depth 20 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… |  |
| rat_prop | high | obj:bowl_1 | rat:taster | bowl_1 / taster (tail_14) | depth 30 mm | 2 | 466-468 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (hips/head) | depth 27 mm | 12 | 280-286,296-298,306,340-342,364,372-374 |  |
| prop_prop | high | obj:egg_1 | obj:egg_2 | egg_whole / egg_whole | depth 14 mm | 225 | 0-28,78-496 |  |
| prop_prop | high | obj:egg_3 | obj:egg_4 | egg_whole / egg_whole | depth 14 mm | 224 | 0-78,130-496 |  |
| needle:rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter_2 / peeler_1 (tail_07) | depth 30 mm | 2 | 240,272 |  |
| needle:prop_prop | high | obj:egg_1 | obj:egg_3 | egg_whole / egg_whole | depth 20 mm | 31 | 240-300 |  |
| needle:prop_prop | high | obj:egg_2 | obj:egg_4 | egg_whole / egg_whole | depth 20 mm | 31 | 240-300 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (ear_01L/spine_01) | depth 25 mm | 15 | 290-302,306-308,364-366,372-374,378,468 |  |
| poke:rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (upper_armL) | depth 23 mm | 21 | 136.4-142,144.5-149.5,154.5,161.5,169.4-… |  |
| needle:rat_prop | high | kitchen | rat:chopper | kitchen_counter_2 / chopper (tail_09) | depth 27 mm | 11 | 252,258-260,274-276,280-286,296-298 |  |
| needle:prop_prop | high | obj:egg_2 | obj:skins_2 | egg_whole / dyn_tomato_skin_merged | depth 20 mm | 31 | 240-300 |  |
| held_vs_surface | high | obj:plating_spider | obj:pot | spider_basket / prop_pot_merged | depth 26 mm | 12 | 250-272 |  |
| poke:prop_prop | high | obj:egg_1 | obj:egg_3 | egg_whole / egg_whole | depth 20 mm | 30 | 136.4-154.5,158.4-161.5,169.4-175.5 |  |
| poke:prop_prop | high | obj:brush | prop:prop_board | brush / prop_board_merged | depth 19 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… |  |
| poke:rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (thighR/hips) | depth 28 mm | 6 | 137,139.5-142,147,149.5 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (hips) | depth 27 mm | 7 | 278-288,298 |  |
| needle:rat_prop | high | obj:bowl_1 | rat:cracker_2 | bowl_1 / cracker_2 (finger_2_02L) | depth 29 mm | 1 | 252 |  |
| prop_prop | high | obj:egg_1 | obj:skins_3 | egg_cracked / dyn_tomato_skin_merged | depth 13 mm | 140 | 216-494 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (hips/hips) | depth 26 mm | 10 | 298,364,372-376,380-382,388-392 |  |
| poke:rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 27 mm | 6 | 146.4-149.5,153.5-154.5 |  |
| needle:rat_prop | high | kitchen | rat:scorer | kitchen_counter_2 / scorer (tail_08) | depth 26 mm | 9 | 240,258,278-286,296-298 |  |
| needle:prop_prop | high | obj:brush | prop:prop_board | brush / prop_board_merged | depth 19 mm | 31 | 240-300 |  |
| held_vs_surface | high | obj:bowl_2 | prop:prop_bowls | bowl_2 / prop_bowls_merged | depth 28 mm | 1 | 498 |  |
| rat_prop | high | obj:ice_bath | rat:plater | prop_ice_bath_merged / plater (hips) | depth 27 mm | 4 | 418-422,440 |  |
| prop_prop | high | obj:egg_2 | obj:egg_3 | egg_cracked / egg_cracked | depth 12 mm | 224 | 0-52,104-496 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (head) | depth 28 mm | 1 | 240 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (thighL) | depth 28 mm | 1 | 302 |  |
| rat_prop | high | obj:plating_spider | rat:plater | spider_basket / plater (forearmL) | depth 23 mm | 15 | 348,468-494 |  |
| poke:prop_prop | high | kitchen | obj:compost | kitchen_counter_1 / compost_bowl | depth 17 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… |  |
| rat_rat | high | rat:noodle_cook | rat:taster | noodle_cook / taster (hips/head) | depth 27 mm | 2 | 2,496 |  |
| needle:prop_prop | high | obj:egg_3 | obj:skins_1 | egg_whole / dyn_tomato_skin_merged | depth 18 mm | 31 | 240-300 |  |
| held_vs_surface | high | kitchen | obj:ladle | kitchen_counter_2 / dyn_ladle_merged | depth 27 mm | 3 | 440-442,454 |  |
| prop_prop | high | kitchen | obj:tomato_2 | kitchen_counter_6 / tom_blanched_skin | depth 11 mm | 129 | 120,144,282-534 |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (hips/spine_01) | depth 26 mm | 4 | 496,504,510,514 |  |
| rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (thighL/hips) | depth 26 mm | 6 | 138-144,148-150 |  |
| prop_prop | high | obj:egg_3 | obj:skins_3 | egg_whole / dyn_tomato_skin_merged | depth 11 mm | 140 | 216-494 |  |
| rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (upper_armL/hips) | depth 24 mm | 10 | 138,156,172,190,262,272,468,482,508-510 |  |
| rat_prop | high | obj:oil_dish | rat:seasoner | oil_dish / seasoner (shinR) | depth 24 mm | 9 | 364,368,390,394,404,408,438,458-460 |  |
| rat_prop | high | obj:plating_spider | rat:cracker_2 | spider_basket / cracker_2 (ear_01R) | depth 26 mm | 5 | 42,66-68,94,122 |  |
| rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (tail_14/hips) | depth 27 mm | 2 | 54,270 |  |
| held_vs_surface | high | obj:egg_4 | obj:plating_spider | egg_cracked / spider_basket | depth 27 mm | 2 | 120-122 |  |
| rat_float | high | rat:scallion_wash | obj:pot |  / prop_pot_merged | gap 27 mm | 1 | 510 |  |
| prop_prop | high | obj:oil_dish | obj:wok_eggs | oil_dish / scrambled_egg | depth 21 mm | 19 | 326-362 |  |
| held_vs_holder | high | obj:dish_whites | rat:taster | dish_whites / taster (ear_01L) | depth 26 mm | 4 | 334,338-342 |  |
| needle:prop_prop | high | kitchen | obj:compost | kitchen_counter_1 / compost_bowl | depth 17 mm | 31 | 240-300 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged / noodle_cook (spine_02) | depth 21 mm | 18 | 20,234,246-272,276-278 |  |
| held_vs_surface | high | obj:egg_3 | obj:plating_spider | egg_cracked / spider_basket | depth 26 mm | 2 | 94-96 |  |
| held_vs_holder | high | obj:colander | rat:plater | prop_colander_merged / plater (spine_01) | depth 25 mm | 5 | 328-332,358-360 |  |
| held_vs_surface | high | obj:egg_2 | obj:plating_spider | egg_cracked / spider_basket | depth 26 mm | 2 | 68-70 |  |
| rat_prop | high | obj:dish_whites | rat:cracker_1 | dish_whites / cracker_1 (ear_01L) | depth 26 mm | 1 | 342 |  |
| poke:prop_prop | high | kitchen | obj:bowl_1 | kitchen_cabinets_13 / bowl_1 | depth 15 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… |  |
| poke:rat_prop | high | obj:tomato_2 | rat:plater | tom_blanched_skin / plater (spine_01) | depth 26 mm | 1 | 154.5 |  |
| poke:held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (finger_1_02L) | depth 25 mm | 6 | 158.4-161.5,169.4-170 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (head) | depth 24 mm | 8 | 362-364,370-372,380,386,392-394 |  |
| held_vs_holder | high | obj:ladle | rat:plater | dyn_ladle_merged / plater (head) | depth 20 mm | 20 | 406-410,414-418,422-426,430-434,440-444,… |  |
| prop_prop | high | obj:pot | obj:sponge | prop_pot_merged / dyn_sponge_merged | depth 10 mm | 119 | 0-24,320,326-534 |  |
| needle:prop_prop | high | obj:egg_1 | obj:skins_1 | egg_whole / dyn_tomato_skin_merged | depth 16 mm | 31 | 240-300 |  |
| needle:prop_prop | high | obj:egg_2 | obj:skins_3 | egg_whole / dyn_tomato_skin_merged | depth 16 mm | 31 | 240-300 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_a | cracker_1 / porter_a (ear_01R/spine_01) | depth 26 mm | 1 | 292 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 25 mm | 5 | 122-126,134-136 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 25 mm | 5 | 156-160,168-170 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 25 mm | 5 | 192-196,202-204 |  |
| poke:rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (tail_14/hips) | depth 24 mm | 5 | 47.5-48.5,139.5,146.4,173 |  |
| rat_prop | high | obj:spider | rat:plater | dyn_spider_merged / plater (spine_01) | depth 25 mm | 3 | 86,120,154 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 4 | 54,138-140,146 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 4 | 172-174,180-182 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 4 | 138.5-139.5,146.4-147 |  |
| rat_prop | high | obj:tomato_1 | rat:plater | tom_blanched_skin / plater (spine_01) | depth 25 mm | 2 | 86,120 |  |
| needle:rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter_2 / peeler_2 (tail_13) | depth 25 mm | 1 | 272 |  |
| held_vs_holder | high | obj:oil_dish | rat:chef | oil_dish / chef (ear_01L) | depth 25 mm | 3 | 280,284-286 |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (ear_01L) | depth 25 mm | 2 | 276-278 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (ear_01R) | depth 24 mm | 4 | 172-174.5 |  |
| poke:held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_counter_2 / tom_blanched_skin | depth 24 mm | 3 | 161.5,170-170.4 |  |
| rat_sunk | high | rat:plater | kitchen |  / kitchen_cabinets_22 | depth 25 mm | 1 | 434 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 3 | 4-8 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (thighR) | depth 24 mm | 5 | 6,10-12,18,52 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged / peeler_2 (tail_14) | depth 19 mm | 19 | 158-160,164-166,170,192-194,200-206,226,… |  |
| poke:rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (head) | depth 17 mm | 25 | 136.4-141.4,143.5-147,151.4-153.5,159-16… |  |
| poke:prop_prop | high | obj:egg_3 | obj:egg_4 | egg_whole / egg_whole | depth 14 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… |  |
| poke:held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 3 | 154.5,158.4-159 |  |
| needle:prop_prop | high | obj:egg_1 | obj:skins_2 | egg_whole / dyn_tomato_skin_merged | depth 15 mm | 31 | 240-300 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (upper_armR) | depth 24 mm | 3 | 60,134,280 |  |
| poke:rat_prop | high | prop:prop_bowls | rat:plater | prop_bowls_merged / plater (head) | depth 16 mm | 26 | 45.4-48.5,138.5-152,154.5,169.4-172.4,17… |  |
| rat_prop | high | obj:ice_bath | rat:porter_b | prop_ice_bath_merged / porter_b (hips) | depth 25 mm | 1 | 490 |  |
| prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 245 | 0-274,288-306,326-362,380-534 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 6-8 |  |
| held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 16-18 |  |
| rat_prop | high | obj:plating_spider | rat:peeler_2 | spider_basket / peeler_2 (ear_01L) | depth 25 mm | 1 | 76 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 190-192 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 156-158 |  |
| prop_prop | high | obj:egg_4 | obj:skins_1 | egg_cracked / dyn_tomato_skin_merged | depth 8 mm | 140 | 216-494 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (finger_4_02R) | depth 24 mm | 2 | 224-226 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets_13 / egg_bowl | depth 8 mm | 118 | 300-534 |  |
| obj_float | high | obj:knife |  |  | gap 8 mm | 145 | 0-22,270-534 |  |
| held_vs_surface | high | obj:tomato_2 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 24 mm | 1 | 92 |  |
| needle:prop_prop | high | obj:egg_3 | obj:skins_2 | egg_whole / dyn_tomato_skin_merged | depth 14 mm | 31 | 240-300 |  |
| rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged / seasoner (spine_01) | depth 23 mm | 6 | 136-138,156,168,278,496 |  |
| poke:held_vs_surface | high | kitchen | obj:tomato_1 | kitchen_counter_2 / tom_blanched_skin | depth 24 mm | 1 | 136.4 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:seasoner | tasting_spoon / seasoner (thighR) | depth 22 mm | 9 | 240-256 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_blanched_skin / cracker_2 (spine_02) | depth 24 mm | 3 | 48-50,134 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_peeled_flesh / scorer (upper_armL) | depth 24 mm | 2 | 32,156 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (thighL) | depth 24 mm | 2 | 350,358 |  |
| rat_rat | high | rat:cracker_1 | rat:noodle_cook | cracker_1 / noodle_cook (head/hips) | depth 24 mm | 1 | 496 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (hips) | depth 22 mm | 8 | 492-506 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets_13 / dyn_chopsticks_b | depth 8 mm | 268 | 0-534 |  |
| rat_prop | high | obj:tasting_spoon | rat:porter_a | tasting_spoon / porter_a (hips) | depth 24 mm | 1 | 278 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (ear_01R/spine_01) | depth 23 mm | 5 | 486,496,502-506 |  |
| held_vs_surface | high | obj:knife | obj:tomato_3 | dyn_knife_merged / tom_peeled_flesh | depth 24 mm | 1 | 242 |  |
| rat_prop | high | obj:plate_egg | rat:seasoner | plate_egg / seasoner (spine_01) | depth 24 mm | 1 | 376 |  |
| rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (tail_01) | depth 24 mm | 1 | 484 |  |
| held_vs_surface | high | obj:egg_1 | obj:plating_spider | egg_cracked / spider_basket | depth 24 mm | 1 | 44 |  |
| rat_prop | high | obj:plating_spider | rat:peeler_1 | dyn_spider_merged / peeler_1 (spine_01) | depth 20 mm | 11 | 134,168,512-520,524-526,532-534 |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (spine_01/thighL) | depth 21 mm | 8 | 138-140,150,168,368,378,466-468 |  |
| poke:rat_prop | high | obj:spider | rat:plater | spider_basket / plater (spine_01) | depth 24 mm | 1 | 154.5 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_2 | cracker_2 / peeler_2 (tail_01/hips) | depth 23 mm | 1 | 60 |  |
| rat_prop | high | obj:tomato_1 | rat:seasoner | tom_scored_skin / seasoner (ear_01R) | depth 23 mm | 1 | 68 |  |
| rat_prop | high | obj:tomato_3 | rat:chopper | tom_peeled_flesh / chopper (head) | depth 23 mm | 1 | 242 |  |
| held_vs_surface | high | obj:colander | obj:plating_spider | colander_body / spider_basket | depth 23 mm | 1 | 340 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 16 mm | 24 | 308,320-338,342-344,362-366,370-374,380-… |  |
| needle:rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (forearmL) | depth 20 mm | 11 | 240,246,266-270,280-286,296-298 |  |
| rat_prop | high | obj:plating_spider | rat:blancher | spider_basket / blancher (hips) | depth 23 mm | 1 | 48 |  |
| held_vs_surface | high | obj:bowl_2 | obj:wok | bowl_2 / prop_wok_merged | depth 23 mm | 1 | 492 |  |
| poke:prop_prop | high | obj:egg_2 | obj:egg_3 | egg_whole / egg_whole | depth 12 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… |  |
| prop_prop | high | obj:ladle | prop:prop_bowls | dyn_ladle_merged / prop_bowls_merged | depth 7 mm | 203 | 0-404 |  |
| rat_prop | high | prop:prop_egg_carton | rat:porter_a | carton_lid / porter_a (hips) | depth 22 mm | 2 | 16,20 |  |
| prop_prop | high | kitchen | obj:noodle_clump_1 | kitchen_counter_2 / dyn_noodles_cooked_merged | depth 23 mm | 1 | 338 |  |
| needle:prop_prop | high | obj:egg_1 | obj:skins_3 | egg_whole / dyn_tomato_skin_merged | depth 13 mm | 31 | 240-300 |  |
| prop_prop | high | obj:egg_4 | obj:skins_2 | egg_cracked / dyn_tomato_skin_merged | depth 6 mm | 140 | 216-494 |  |
| rat_rat | high | rat:chopper | rat:peeler_2 | chopper / peeler_2 (upper_armR/hips) | depth 22 mm | 4 | 52-54,262,512 |  |
| rat_rat | high | rat:peeler_1 | rat:scorer | peeler_1 / scorer (ear_01L/spine_01) | depth 21 mm | 7 | 54,72,212,268-270,466-468 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_09) | depth 22 mm | 2 | 38,50 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_1 | prop_ice_bath_merged / tom_scored_skin | depth 22 mm | 2 | 66,132 |  |
| rat_prop | high | obj:dish_whites | rat:blancher | dish_whites / blancher (shinR) | depth 22 mm | 1 | 30 |  |
| rat_prop | high | obj:dish_greens | rat:peeler_1 | dish_greens / peeler_1 (tail_01) | depth 22 mm | 1 | 488 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (tail_01/spine_02) | depth 20 mm | 8 | 6,18,32,42-44,262,270-272 |  |
| held_vs_surface | high | obj:bowl_1 | obj:dish_greens | bowl_1 / dish_greens | depth 22 mm | 1 | 418 |  |
| poke:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged / blancher (spine_01) | depth 17 mm | 18 | 139.5-147,151.4-154.5,158.4-161.5,170,17… |  |
| needle:prop_prop | high | obj:egg_1 | obj:egg_2 | egg_whole / egg_whole | depth 12 mm | 31 | 240-300 |  |
| needle:prop_prop | high | obj:egg_2 | obj:egg_3 | egg_whole / egg_whole | depth 12 mm | 31 | 240-300 |  |
| needle:prop_prop | high | obj:egg_3 | obj:egg_4 | egg_whole / egg_whole | depth 12 mm | 31 | 240-300 |  |
| poke:held_vs_surface | high | obj:egg_1 | obj:plating_spider | egg_cracked / spider_basket | depth 22 mm | 1 | 45.4 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged / chopper (tail_07) | depth 19 mm | 11 | 2,6-8,14-16,20,242,246,264-268 |  |
| rat_prop | high | obj:wok | rat:peeler_1 | prop_wok_merged / peeler_1 (hips) | depth 22 mm | 1 | 186 |  |
| poke:rat_prop | high | obj:carton | rat:peeler_1 | carton / peeler_1 (hips) | depth 16 mm | 18 | 136.4-137,139.5-144.5,147-149.5,169.4-17… |  |
| poke:prop_prop | high | obj:tomato_2 | prop:prop_bowls | tom_blanched_skin / prop_bowls_merged | depth 22 mm | 1 | 153.5 |  |
| poke:prop_prop | high | obj:egg_1 | obj:egg_2 | egg_cracked / egg_whole | depth 12 mm | 30 | 136.4-154.5,158.4-161.5,169.4-175.5 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (spine_01/ear_01R) | depth 21 mm | 2 | 134,168 |  |
| prop_prop | high | kitchen | obj:wok_eggs | kitchen_counter_2 / scrambled_egg | depth 15 mm | 20 | 326-362,366 |  |
| poke:rat_sunk | high | rat:peeler_2 | prop:prop_board |  / prop_board_merged | depth 22 mm | 1 | 158.4 |  |
| held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 21 mm | 3 | 54-56,70 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 21 mm | 3 | 80-82,96 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 21 mm | 3 | 106-108,122 |  |
| poke:prop_prop | high | obj:pot | obj:tomato_2 | prop_pot_merged / tom_blanched_skin | depth 21 mm | 3 | 142,144.5,151.4 |  |
| rat_prop | high | obj:bowl_1 | rat:seasoner | bowl_1 / seasoner (tail_08) | depth 21 mm | 2 | 466-468 |  |
| rat_prop | high | obj:recipe_card | rat:cracker_1 | recipe_card / cracker_1 (hips) | depth 18 mm | 12 | 0-2,12,16-20,24,186,196-198,202,240 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_1 | cracker_1 / peeler_1 (thighL/spine_01) | depth 21 mm | 2 | 134,168 |  |
| poke:rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged / peeler_2 (toeR) | depth 19 mm | 8 | 158.4-160.5,169.4-171.4 |  |
| rat_prop | high | obj:tomato_2 | rat:seasoner | tom_scored_skin / seasoner (spine_01) | depth 21 mm | 1 | 66 |  |
| rat_prop | high | obj:plating_spider | rat:chopper | spider_basket / chopper (shinL) | depth 21 mm | 1 | 488 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (shinL) | depth 16 mm | 18 | 104-108,466-494 |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 21 mm | 2 | 30,44 |  |
| held_vs_surface | high | obj:egg_bowl | obj:oil_dish | egg_bowl / oil_dish | depth 21 mm | 2 | 286,298 |  |
| rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (hips/ear_01L) | depth 21 mm | 1 | 24 |  |
| rat_prop | high | obj:dish_greens | rat:blancher | dish_greens / blancher (tail_07) | depth 21 mm | 1 | 32 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (spine_02) | depth 18 mm | 10 | 308-318,324,364,376-378 |  |
| held_vs_surface | high | kitchen | obj:egg_2 | kitchen_counter_2 / egg_whole | depth 20 mm | 3 | 62-64,68 |  |
| rat_prop | high | obj:carton | rat:peeler_1 | carton / peeler_1 (hips) | depth 16 mm | 16 | 136-144,148,170-184,204-206 |  |
| held_vs_surface | high | kitchen | obj:egg_3 | kitchen_counter_2 / egg_whole | depth 20 mm | 3 | 88-90,94 |  |
| held_vs_surface | high | kitchen | obj:egg_1 | kitchen_counter_2 / egg_whole | depth 21 mm | 2 | 36-38 |  |
| needle:prop_prop | high | obj:egg_3 | obj:skins_3 | egg_whole / dyn_tomato_skin_merged | depth 11 mm | 31 | 240-300 |  |
| held_vs_surface | high | kitchen | obj:egg_4 | kitchen_counter_2 / egg_whole | depth 20 mm | 2 | 114-116 |  |
| needle:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets_4 / blancher (tail_13) | depth 12 mm | 26 | 240-244,254-270,274-300 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged / scorer (tail_05) | depth 19 mm | 6 | 2,8,12,16-18,26 |  |
| rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (shinR/hips) | depth 20 mm | 3 | 40,468,482 |  |
| held_vs_holder | high | obj:plate_egg | rat:taster | plate_egg / taster (spine_02) | depth 20 mm | 2 | 370-372 |  |
| rat_sunk | high | rat:noodle_cook | prop:props_dressing_merged |  / props_dressing_merged | depth 21 mm | 1 | 32 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_a | peeler_1 / porter_a (spine_02/upper_armR) | depth 20 mm | 1 | 192 |  |
| prop_prop | high | obj:carton | obj:noodles | carton / dyn_noodles_cooked_merged | depth 17 mm | 10 | 334-352 |  |
| held_vs_surface | high | obj:plating_spider | obj:wok_spoon | spider_basket / spoon | depth 20 mm | 1 | 304 |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (hips) | depth 20 mm | 2 | 286,396 |  |
| rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (thighR/spine_01) | depth 19 mm | 4 | 378-382,484 |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_cabinets_13 | depth 20 mm | 1 | 500 |  |
| prop_prop | high | obj:carton | obj:colander | carton / colander_body | depth 16 mm | 12 | 334-356 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged / chopper (head) | depth 19 mm | 2 | 240-242 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (spine_02/thighL) | depth 20 mm | 1 | 22 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 16 mm | 13 | 302,402,410-412,418,424-426,432-434,440,… |  |
| held_vs_surface | high | obj:tomato_3 | prop:prop_board | tom_peeled_flesh / prop_board_merged | depth 19 mm | 3 | 16,226-228 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged / blancher (tail_05) | depth 19 mm | 3 | 22,36-38 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_2 | egg_whole / cracker_2 (tail_09) | depth 20 mm | 1 | 34 |  |
| held_vs_surface | high | kitchen | obj:tomato_3 | kitchen_room_8 / tom_blanched_skin | depth 20 mm | 1 | 192 |  |
| rat_prop | high | obj:compost | rat:noodle_cook | compost_bowl / noodle_cook (spine_01) | depth 19 mm | 3 | 38-40,494 |  |
| rat_rat | high | rat:cracker_2 | rat:noodle_cook | cracker_2 / noodle_cook (upper_armR/thighL) | depth 20 mm | 1 | 496 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (forearmR) | depth 19 mm | 2 | 40-42 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged / peeler_1 (spine_01) | depth 17 mm | 8 | 66,128-132,162-164,198-200 |  |
| rat_rat | high | rat:porter_b | rat:taster | porter_b / taster (spine_01/head) | depth 19 mm | 2 | 484-486 |  |
| poke:held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged / spider_basket | depth 19 mm | 1 | 144.5 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_peeled_flesh / prop_board_merged | depth 19 mm | 2 | 158-160 |  |
| poke:prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… |  |
| held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_counter_2 / tom_blanched_skin | depth 18 mm | 5 | 8,68,166,170,192 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_board | tom_whole_skin / prop_board_merged | depth 19 mm | 2 | 6,192 |  |
| rat_sunk | high | rat:scallion_cut | kitchen |  / kitchen_cabinets_13 | depth 19 mm | 1 | 494 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (head) | depth 15 mm | 12 | 324-328,334,340-342,346,352-354,358,364-… |  |
| rat_prop | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (spine_01) | depth 19 mm | 2 | 370-372 |  |
| held_vs_surface | high | obj:scallions | prop:prop_board | scal_whole_leaves / prop_board_merged | depth 19 mm | 1 | 22 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_3 | recipe_card / tom_scored_skin | depth 19 mm | 1 | 82 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (forearmL) | depth 19 mm | 2 | 18-20 |  |
| rat_prop | high | prop:prop_board | rat:plater | prop_board_merged / plater (tail_07) | depth 19 mm | 2 | 454-456 |  |
| rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged / peeler_2 (hips) | depth 18 mm | 3 | 174-176,208 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (forearmR) | depth 18 mm | 2 | 18-20 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (head) | depth 18 mm | 2 | 290,296 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_1 | egg_whole / cracker_1 (tail_06) | depth 19 mm | 1 | 30 |  |
| rat_prop | high | obj:egg_bowl | rat:chopper | egg_bowl / chopper (thighL) | depth 19 mm | 1 | 492 |  |
| rat_prop | high | obj:carton | rat:cracker_1 | carton / cracker_1 (tail_07) | depth 17 mm | 6 | 30-32,78,302,398,464 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets_13 / dyn_chopsticks_b | depth 8 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… |  |
| rat_prop | high | obj:plating_spider | rat:taster | dyn_spider_merged / taster (spine_02) | depth 18 mm | 3 | 366,370,496 |  |
| prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 8 mm | 33 | 470-534 |  |
| rat_prop | high | obj:ice_bath | rat:scorer | prop_ice_bath_merged / scorer (hips) | depth 19 mm | 1 | 64 |  |
| needle:prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 31 | 240-300 |  |
| rat_rat | high | rat:peeler_1 | rat:seasoner | peeler_1 / seasoner (hips/toeR) | depth 18 mm | 2 | 168,194 |  |
| needle:rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (tail_14/hips) | depth 18 mm | 2 | 266,298 |  |
| rat_prop | high | obj:bowl_3 | rat:seasoner | bowl_3 / seasoner (toeR) | depth 18 mm | 1 | 488 |  |
| held_vs_surface | high | kitchen | obj:tomato_1 | kitchen_counter_2 / tom_blanched_skin | depth 18 mm | 3 | 72,132,136 |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (toeL) | depth 18 mm | 3 | 118,124,152 |  |
| rat_prop | high | obj:egg_bowl | rat:peeler_1 | egg_bowl / peeler_1 (spine_01) | depth 18 mm | 2 | 116,150 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged / peeler_2 (spine_01) | depth 17 mm | 4 | 142-144,148,152 |  |
| needle:prop_prop | high | obj:egg_4 | obj:skins_1 | egg_whole / dyn_tomato_skin_merged | depth 8 mm | 31 | 240-300 |  |
| prop_prop | high | obj:pot | obj:tomato_1 | prop_pot_merged / tom_blanched_skin | depth 18 mm | 1 | 110 |  |
| needle:prop_prop | high | obj:egg_1 | obj:egg_4 | egg_whole / egg_whole | depth 8 mm | 31 | 240-300 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (shoulderL/ear_01L) | depth 17 mm | 3 | 137,139.5-141.4 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (ear_01R) | depth 18 mm | 2 | 18-20 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (finger_4_02L) | depth 18 mm | 2 | 47.5-48.5 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_blanched_skin / peeler_2 (head) | depth 17 mm | 3 | 139.5,144.5,153.5 |  |
| rat_prop | high | prop:prop_board | rat:porter_b | prop_board_merged / porter_b (tail_07) | depth 16 mm | 7 | 0,470-480 |  |
| rat_prop | high | obj:dish_whites | rat:chef | dish_whites / chef (chest) | depth 18 mm | 1 | 396 |  |
| poke:prop_prop | high | obj:egg_1 | obj:egg_4 | egg_whole / egg_whole | depth 8 mm | 30 | 136.4-154.5,158.4-161.5,169.4-175.5 |  |
| rat_prop | high | obj:tomato_2 | rat:scorer | tom_scored_skin / scorer (head) | depth 17 mm | 2 | 52,190 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets_13 / dyn_chopsticks_b | depth 8 mm | 31 | 240-300 |  |
| rat_prop | high | obj:bowl_3 | rat:cracker_2 | bowl_3 / cracker_2 (ear_01R) | depth 17 mm | 2 | 466-468 |  |
| poke:rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged / peeler_2 (hips) | depth 17 mm | 2 | 174.5-175.5 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged / peeler_2 (spine_01) | depth 17 mm | 4 | 176-178,182,186 |  |
| prop_prop | high | obj:carton | obj:noodle_clump_1 | carton / dyn_noodles_cooked_merged | depth 18 mm | 1 | 338 |  |
| poke:prop_prop | high | obj:ladle | prop:prop_bowls | dyn_ladle_merged / prop_bowls_merged | depth 7 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… |  |
| poke:rat_prop | high | obj:egg_bowl | rat:blancher | egg_bowl / blancher (hips) | depth 17 mm | 2 | 47.5-48.5 |  |
| rat_prop | high | obj:pot | rat:blancher | prop_pot_merged / blancher (spine_01) | depth 16 mm | 6 | 90,110,124,158-160,178 |  |
| rat_prop | high | obj:egg_bowl | rat:blancher | egg_bowl / blancher (thighL) | depth 17 mm | 1 | 48 |  |
| rat_prop | high | obj:egg_bowl | rat:plater | egg_bowl / plater (head) | depth 17 mm | 1 | 466 |  |
| rat_prop | high | obj:tomato_2 | rat:cracker_1 | tom_blanched_skin / cracker_1 (tail_11) | depth 17 mm | 3 | 50,166-168 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged / plater (head) | depth 17 mm | 3 | 328-332 |  |
| rat_prop | high | obj:dish_greens | rat:cracker_2 | dish_greens / cracker_2 (thighR) | depth 17 mm | 1 | 418 |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged / porter_a (footR) | depth 17 mm | 2 | 308,512 |  |
| rat_rat | high | rat:cracker_2 | rat:scorer | cracker_2 / scorer (head/spine_02) | depth 17 mm | 1 | 74 |  |
| rat_prop | high | obj:tasting_spoon | rat:blancher | tasting_spoon / blancher (upper_armR) | depth 14 mm | 9 | 12,148-150,364-366,370-372,376-378 |  |
| rat_rat | high | rat:blancher | rat:plater | blancher / plater (tail_07/head) | depth 16 mm | 2 | 96,440 |  |
| poke:held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged / peeler_2 (spine_01) | depth 15 mm | 6 | 141.4-142,144.5,148.5,151.4-152 |  |
| held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged / prop_board_merged | depth 17 mm | 1 | 242 |  |
| rat_prop | high | prop:prop_board | rat:peeler_1 | prop_board_merged / peeler_1 (footR) | depth 17 mm | 1 | 484 |  |
| rat_rat | high | rat:chef | rat:noodle_cook | chef / noodle_cook (tail_14/chest) | depth 17 mm | 1 | 496 |  |
| needle:prop_prop | high | obj:ladle | prop:prop_bowls | dyn_ladle_merged / prop_bowls_merged | depth 7 mm | 31 | 240-300 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (tail_01) | depth 16 mm | 3 | 42,276,366 |  |
| rat_prop | high | obj:carton | rat:seasoner | carton / seasoner (forearmR) | depth 16 mm | 2 | 466-468 |  |
| poke:rat_prop | high | obj:plating_spider | rat:cracker_1 | spider_basket / cracker_1 (forearmR) | depth 12 mm | 15 | 136.4-149.5,153.5-154.5,159 |  |
| poke:rat_prop | high | kitchen | rat:taster | kitchen_counter_2 / taster (tail_07) | depth 14 mm | 9 | 46-48.5,143.5,151.4-152,158.4-160.5 |  |
| rat_sunk | high | rat:scallion_cut | obj:dish_greens |  / fill | depth 16 mm | 1 | 410 |  |
| needle:prop_prop | high | obj:egg_4 | obj:skins_2 | egg_whole / dyn_tomato_skin_merged | depth 6 mm | 31 | 240-300 |  |
| held_vs_surface | high | obj:egg_3 | obj:egg_bowl | egg_cracked / egg_bowl | depth 16 mm | 2 | 94-96 |  |
| rat_prop | high | obj:carton | rat:porter_a | carton / porter_a (hips) | depth 16 mm | 2 | 300-302 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged / blancher (head) | depth 6 mm | 32 | 88-94,104-112,116-120,124-128,138-146,15… |  |
| needle:rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (head/head) | depth 15 mm | 5 | 264-272 |  |
| needle:held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged / chopper (head) | depth 16 mm | 2 | 240,252 |  |
| poke:rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged / seasoner (spine_01) | depth 16 mm | 2 | 136.4,138.5 |  |
| held_vs_surface | high | obj:knife | obj:tomato_2 | dyn_knife_merged / tom_whole_skin | depth 16 mm | 1 | 36 |  |
| poke:rat_prop | high | obj:pot | rat:blancher | prop_pot_merged / blancher (shoulderL) | depth 15 mm | 5 | 143.5-144.5,158.4-160.5 |  |
| rat_prop | high | obj:dish_whites | rat:peeler_1 | dish_whites / peeler_1 (ear_01L) | depth 16 mm | 1 | 330 |  |
| rat_rat | high | rat:scorer | rat:seasoner | scorer / seasoner (ear_01L/hips) | depth 16 mm | 2 | 72,96 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_2 | recipe_card / tom_scored_skin | depth 16 mm | 1 | 60 |  |
| poke:held_vs_surface | high | obj:spider | prop:prop_bowls | spider_basket / prop_bowls_merged | depth 16 mm | 1 | 153.5 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_3 | prop_ice_bath_merged / tom_blanched_skin | depth 15 mm | 2 | 84,196 |  |
| rat_prop | high | obj:tomato_2 | rat:taster | tom_scored_skin / taster (tail_10) | depth 16 mm | 1 | 66 |  |
| rat_prop | high | obj:dish_whites | rat:porter_a | dish_whites / porter_a (footL) | depth 16 mm | 1 | 314 |  |
| poke:rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (ear_01R/shoulderR) | depth 16 mm | 1 | 143.5 |  |
| poke:rat_prop | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (head) | depth 16 mm | 1 | 152 |  |
| held_vs_holder | high | obj:compost | rat:porter_a | compost_bowl / porter_a (head) | depth 15 mm | 3 | 502-506 |  |
| needle:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (tail_07) | depth 10 mm | 18 | 258-264,274-300 |  |
| rat_rat | high | rat:chef | rat:chopper | chef / chopper (head/head) | depth 14 mm | 7 | 310,356,428,438,446,456-458 |  |
| needle:prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 6 mm | 31 | 240-300 |  |
| rat_rat | high | rat:peeler_2 | rat:taster | peeler_2 / taster (tail_11/thighL) | depth 15 mm | 4 | 68,522-524,530 |  |
| poke:rat_prop | high | obj:pot | rat:peeler_1 | prop_pot_merged / peeler_1 (head) | depth 15 mm | 1 | 158.4 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged / scorer (head) | depth 15 mm | 3 | 24-28 |  |
| rat_rat | high | rat:chopper | rat:cracker_1 | chopper / cracker_1 (tail_14/hips) | depth 14 mm | 6 | 50-52,280,298,466,488 |  |
| poke:rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (hips) | depth 15 mm | 3 | 45.4-47.5 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 17 | 38,102-104,116-118,134,142,166-168,204,2… |  |
| held_vs_surface | high | obj:egg_4 | obj:egg_bowl | egg_cracked / egg_bowl | depth 15 mm | 2 | 120-122 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_board | tom_quartered_1_1 / prop_board_merged | depth 15 mm | 1 | 258 |  |
| rat_sunk | high | rat:chopper | kitchen |  / kitchen_cabinets_13 | depth 15 mm | 1 | 494 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (hips) | depth 15 mm | 2 | 46-48 |  |
| held_vs_surface | high | obj:bowl_2 | obj:egg_bowl | bowl_2 / egg_bowl | depth 15 mm | 1 | 492 |  |
| needle:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (tail_08/hips) | depth 15 mm | 1 | 256 |  |
| held_vs_surface | high | obj:egg_2 | obj:egg_bowl | egg_cracked / egg_bowl | depth 14 mm | 2 | 68-70 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_blanched_skin / peeler_2 (forearmL) | depth 14 mm | 1 | 173 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged / scorer (shoulderL) | depth 10 mm | 13 | 12,108-112,126-128,150-152,198,220,226-2… |  |
| rat_rat | high | rat:cracker_2 | rat:plater | cracker_2 / plater (tail_10/thighL) | depth 14 mm | 3 | 344,356,458 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:porter_b | prop_scallion_dishes_merged / porter_b (head) | depth 14 mm | 3 | 524-526,534 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_quartered_3_1 / chopper (head) | depth 14 mm | 2 | 278-280 |  |
| needle:rat_prop | high | obj:wok | rat:porter_b | prop_wok_merged / porter_b (shinR) | depth 12 mm | 9 | 240-256 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_b | peeler_2 / porter_b (chest/finger_4_02L) | depth 14 mm | 2 | 22,482 |  |
| poke:rat_rat | high | rat:blancher | rat:plater | blancher / plater (tail_07/head) | depth 14 mm | 1 | 136.4 |  |
| rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (spine_02/tail_14) | depth 14 mm | 2 | 58,280 |  |
| rat_prop | high | obj:carton | rat:blancher | carton / blancher (ear_01L) | depth 14 mm | 2 | 44,488 |  |
| needle:rat_prop | high | prop:prop_bowls | rat:plater | prop_bowls_merged / plater (head) | depth 14 mm | 1 | 240 |  |
| poke:held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged / peeler_2 (spine_01) | depth 14 mm | 1 | 175.5 |  |
| poke:rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged / peeler_1 (head) | depth 14 mm | 1 | 161.5 |  |
| held_vs_surface | high | kitchen | obj:knife | kitchen_counter_2 / dyn_knife_merged | depth 13 mm | 2 | 26,254 |  |
| rat_prop | high | obj:dish_whites | rat:chopper | dish_whites / chopper (tail_07) | depth 14 mm | 1 | 380 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (tail_13) | depth 10 mm | 11 | 22,26,34,56,114,144,172-174,222,240,268 |  |
| held_vs_surface | high | obj:carton | obj:egg_4 | carton / egg_whole | depth 14 mm | 1 | 106 |  |
| held_vs_surface | high | obj:compost | prop:prop_board | compost_bowl / prop_board_merged | depth 13 mm | 2 | 486-488 |  |
| rat_rat | high | rat:blancher | rat:peeler_1 | blancher / peeler_1 (hips/ear_01L) | depth 13 mm | 1 | 118 |  |
| held_vs_holder | high | obj:wok_spoon | rat:taster | spoon / taster (shoulderL) | depth 13 mm | 1 | 378 |  |
| rat_prop | high | obj:wok | rat:chopper | prop_wok_merged / chopper (chest) | depth 13 mm | 1 | 492 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 13 mm | 2 | 42,68 |  |
| rat_prop | high | obj:recipe_card | rat:blancher | recipe_card / blancher (spine_01) | depth 13 mm | 1 | 20 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:noodle_cook | tom_scored_skin / noodle_cook (ear_01R) | depth 13 mm | 1 | 159 |  |
| rat_prop | high | obj:egg_3 | rat:porter_a | egg_whole / porter_a (ear_01R) | depth 13 mm | 2 | 18-20 |  |
| rat_prop | high | obj:egg_4 | rat:porter_a | egg_whole / porter_a (ear_01L) | depth 13 mm | 2 | 18-20 |  |
| poke:rat_prop | high | obj:ladle | rat:plater | dyn_ladle_merged / plater (head) | depth 11 mm | 7 | 47.5-48.5,139.5,142,149.5-151.4,174.5 |  |
| rat_prop | high | prop:prop_board | rat:cracker_1 | prop_board_merged / cracker_1 (tail_10) | depth 13 mm | 1 | 128 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (forearmR) | depth 12 mm | 4 | 30,78,92,98 |  |
| poke:rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (shoulderL/tail_14) | depth 12 mm | 3 | 144.5,172-173 |  |
| rat_prop | high | obj:wok | rat:plater | prop_wok_merged / plater (head) | depth 13 mm | 1 | 330 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (tail_13) | depth 11 mm | 6 | 136.4-138.5,153.5,172,175.5 |  |
| rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 12 mm | 2 | 66,72 |  |
| rat_prop | high | obj:egg_bowl | rat:peeler_2 | egg_bowl / peeler_2 (head) | depth 12 mm | 1 | 76 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 6 mm | 21 | 236-276 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged / tom_peeled_flesh | depth 12 mm | 2 | 244-246 |  |
| rat_sunk | high | rat:noodle_cook | obj:compost |  / compost_contents | depth 12 mm | 1 | 38 |  |
| prop_prop | high | obj:carton | obj:noodle_clump_2 | carton / dyn_noodles_cooked_merged | depth 12 mm | 1 | 346 |  |
| poke:held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_cracked / cracker_1 (finger_1_02R) | depth 12 mm | 1 | 45.4 |  |
| rat_sunk | high | rat:chopper | obj:sugar_jar |  / sugar_contents | depth 12 mm | 1 | 66 |  |
| rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged / cracker_2 (head) | depth 12 mm | 2 | 296-298 |  |
| held_vs_surface | high | obj:pot | obj:towel | prop_pot_merged / towel | depth 12 mm | 1 | 322 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (spine_01) | depth 12 mm | 2 | 296-298 |  |
| rat_rat | high | rat:peeler_1 | rat:plater | peeler_1 / plater (tail_07/head) | depth 12 mm | 1 | 158 |  |
| rat_prop | high | misc:letterboard | rat:taster | ? / taster (head) | depth 10 mm | 6 | 324-332,338 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:cracker_1 | tom_blanched_skin / cracker_1 (tail_11) | depth 12 mm | 1 | 161.5 |  |
| poke:rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged / scorer (shoulderL) | depth 10 mm | 6 | 148.5-152,158.4-159 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged / peeler_1 (head) | depth 11 mm | 2 | 210-212 |  |
| rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged / seasoner (chest) | depth 11 mm | 1 | 292 |  |
| needle:rat_prop | high | misc:letterboard | rat:peeler_1 | ? / peeler_1 (tail_14) | depth 10 mm | 5 | 276,280-286 |  |
| rat_prop | high | obj:brush | rat:porter_a | brush / porter_a (thighR) | depth 11 mm | 1 | 308 |  |
| prop_prop | high | obj:noodle_clump_2 | obj:noodles | dyn_noodles_cooked_merged / dyn_noodles_cooked_merged | depth 11 mm | 1 | 346 |  |
| rat_prop | high | obj:skins_1 | rat:scorer | dyn_tomato_skin_merged / scorer (thighR) | depth 11 mm | 1 | 504 |  |
| needle:rat_prop | high | obj:recipe_card | rat:cracker_1 | recipe_card / cracker_1 (head) | depth 11 mm | 1 | 240 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged / peeler_2 (thighL) | depth 11 mm | 1 | 208 |  |
| rat_prop | high | obj:skins_2 | rat:scorer | dyn_tomato_skin_merged / scorer (thighR) | depth 11 mm | 1 | 504 |  |
| prop_prop | high | obj:noodles | obj:wok | dyn_noodles_cooked_merged / prop_wok_merged | depth 11 mm | 1 | 330 |  |
| rat_prop | high | obj:recipe_card | rat:chopper | recipe_card / chopper (head) | depth 11 mm | 1 | 502 |  |
| poke:prop_prop | high | obj:bowl_2 | obj:tomato_2 | bowl_2 / tom_blanched_skin | depth 11 mm | 1 | 153.5 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged / peeler_1 (head) | depth 10 mm | 2 | 210-212 |  |
| held_vs_holder | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (head) | depth 10 mm | 2 | 242-244 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (spine_01/finger_3_01R) | depth 11 mm | 1 | 284 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_2 | prop_ice_bath_merged / peeler_2 (thighR) | depth 10 mm | 1 | 66 |  |
| needle:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets_4 / seasoner (tail_11) | depth 10 mm | 3 | 254-258 |  |
| poke:held_vs_surface | high | obj:pot | obj:tomato_2 | prop_pot_merged / tom_blanched_skin | depth 10 mm | 1 | 158.4 |  |
| rat_prop | high | obj:skins_3 | rat:scorer | dyn_tomato_skin_merged / scorer (hips) | depth 10 mm | 1 | 504 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (forearmR) | depth 10 mm | 2 | 140,154 |  |
| held_vs_surface | high | misc:letterboard | obj:dish_whites | ? / dish_whites | depth 10 mm | 1 | 338 |  |
| rat_prop | high | misc:posters | rat:plater | ? / plater (ear_01R) | depth 9 mm | 3 | 434-438 |  |
| rat_prop | high | misc:letterboard | rat:porter_b | ? / porter_b (thighR) | depth 10 mm | 1 | 302 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_peeling_skin / peeler_2 (thighL) | depth 10 mm | 2 | 214,222 |  |
| rat_prop | high | obj:spider | rat:porter_b | spider_basket / porter_b (tail_13) | depth 10 mm | 1 | 290 |  |
| prop_prop | high | obj:colander | obj:noodle_clump_1 | colander_body / dyn_noodles_cooked_merged | depth 10 mm | 1 | 338 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (ear_01L) | depth 9 mm | 3 | 234-238 |  |
| held_vs_surface | high | obj:pot | obj:sponge | prop_pot_merged / dyn_sponge_merged | depth 9 mm | 2 | 322-324 |  |
| rat_prop | high | obj:scallion_knife | rat:porter_b | dyn_knife_merged / porter_b (head) | depth 9 mm | 2 | 516-518 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_13) | depth 9 mm | 2 | 38,254 |  |
| held_vs_surface | high | obj:oil_dish | obj:wok_spoon | oil_dish / spoon | depth 9 mm | 1 | 306 |  |
| held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged / spider_basket | depth 9 mm | 1 | 110 |  |
| rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged / noodle_cook (spine_02) | depth 9 mm | 1 | 20 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (tail_13/shinL) | depth 9 mm | 1 | 482 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:seasoner | tasting_spoon / seasoner (upper_armR) | depth 7 mm | 6 | 169.4-172.4,175.5 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (forearmR) | depth 9 mm | 2 | 174,188 |  |
| rat_rat | high | rat:plater | rat:seasoner | plater / seasoner (head/head) | depth 9 mm | 2 | 402,440 |  |
| held_vs_surface | high | obj:carton | obj:plating_spider | carton / dyn_spider_merged | depth 9 mm | 1 | 338 |  |
| rat_rat | high | rat:blancher | rat:taster | blancher / taster (tail_14/shinR) | depth 8 mm | 2 | 12,116 |  |
| needle:rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_08) | depth 8 mm | 2 | 298-300 |  |
| rat_prop | high | obj:plating_spider | rat:seasoner | dyn_spider_merged / seasoner (thighL) | depth 8 mm | 2 | 140,168 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged / peeler_1 (head) | depth 8 mm | 2 | 210-212 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_b | egg_bowl / porter_b (thighR) | depth 8 mm | 1 | 492 |  |
| poke:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets_13 / tom_scored_skin | depth 8 mm | 1 | 154.5 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 3 | 18-22 |  |
| rat_prop | high | obj:plate_egg | rat:chef | plate_egg / chef (thighL) | depth 8 mm | 2 | 376-378 |  |
| rat_prop | high | obj:spider | rat:peeler_1 | spider_basket / peeler_1 (footR) | depth 8 mm | 1 | 74 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:cracker_2 | tom_scored_skin / cracker_2 (thighL) | depth 8 mm | 1 | 47.5 |  |
| poke:held_vs_surface | high | obj:carton | obj:tomato_2 | carton / tom_blanched_skin | depth 8 mm | 1 | 169.4 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged / dyn_spider_merged | depth 6 mm | 8 | 254-256,260,264-268,272,338 |  |
| held_vs_surface | high | obj:chopsticks | obj:plating_spider | dyn_chopsticks_b / spider_basket | depth 8 mm | 1 | 162 |  |
| rat_rat | high | rat:porter_a | rat:taster | porter_a / taster (thighL/shoulderL) | depth 8 mm | 1 | 292 |  |
| held_vs_surface | high | obj:carton | obj:tomato_3 | carton / tom_blanched_skin | depth 8 mm | 1 | 204 |  |
| prop_prop | high | obj:noodle_clump_1 | obj:noodles | dyn_noodles_cooked_merged / dyn_noodles_cooked_merged | depth 8 mm | 1 | 338 |  |
| rat_prop | high | obj:bowl_3 | rat:blancher | bowl_3 / blancher (thighR) | depth 8 mm | 1 | 484 |  |
| held_vs_holder | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 7 mm | 3 | 304,396-398 |  |
| rat_prop | high | obj:wok_spoon | rat:porter_a | spoon / porter_a (shinL) | depth 8 mm | 1 | 502 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / carton_lid | depth 5 mm | 9 | 0-16 |  |
| rat_prop | high | obj:egg_2 | rat:peeler_2 | egg_cracked / peeler_2 (head) | depth 8 mm | 1 | 76 |  |
| held_vs_surface | high | obj:dish_greens | obj:dish_whites | dish_greens / dish_whites | depth 8 mm | 1 | 328 |  |
| poke:held_vs_surface | high | obj:bowl_3 | obj:spider | bowl_3 / spider_basket | depth 8 mm | 1 | 153.5 |  |
| rat_rat | high | rat:chef | rat:porter_b | chef / porter_b (tail_08/shinL) | depth 7 mm | 1 | 240 |  |
| needle:rat_rat | high | rat:chef | rat:porter_b | chef / porter_b (tail_08/shinL) | depth 7 mm | 1 | 240 |  |
| rat_prop | high | obj:plating_spider | rat:porter_a | spider_basket / porter_a (shinR) | depth 5 mm | 7 | 296,470-480 |  |
| needle:rat_prop | high | prop:prop_bowls | rat:porter_a | prop_bowls_merged / porter_a (tail_13) | depth 7 mm | 1 | 300 |  |
| prop_prop | high | obj:egg_2 | obj:egg_bowl | egg_whole / egg_bowl | depth 6 mm | 4 | 66,72-76 |  |
| needle:rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (tail_13) | depth 6 mm | 3 | 246,250,254 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged / tom_quartered_0_1 | depth 6 mm | 3 | 260-264 |  |
| needle:rat_rat | high | rat:seasoner | rat:taster | seasoner / taster (tail_14/neck) | depth 6 mm | 2 | 240,250 |  |
| held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets_22 / prop_pot_merged | depth 6 mm | 4 | 44,52,292,298 |  |
| rat_prop | high | obj:egg_4 | rat:scorer | egg_whole / scorer (tail_01) | depth 7 mm | 1 | 492 |  |
| prop_prop | high | obj:egg_3 | obj:egg_bowl | egg_whole / egg_bowl | depth 6 mm | 3 | 92,98-100 |  |
| rat_prop | high | obj:tomato_2 | rat:cracker_2 | tom_blanched_skin / cracker_2 (spine_01) | depth 7 mm | 1 | 168 |  |
| rat_prop | high | obj:egg_3 | rat:blancher | egg_whole / blancher (thighR) | depth 7 mm | 1 | 44 |  |
| needle:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter_2 / cracker_2 (tail_05) | depth 7 mm | 1 | 240 |  |
| held_vs_surface | high | obj:tomato_1 | obj:tomato_2 | tom_whole_skin / tom_whole_skin | depth 6 mm | 1 | 8 |  |
| prop_prop | high | obj:pot | obj:tomato_2 | prop_pot_merged / tom_blanched_skin | depth 6 mm | 1 | 142 |  |
| rat_rat | high | rat:chopper | rat:porter_b | chopper / porter_b (tail_14/thighR) | depth 6 mm | 1 | 484 |  |
| rat_prop | high | obj:sugar_jar | rat:seasoner | sugar_contents / seasoner (thighL) | depth 6 mm | 3 | 12,190,458 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (toeR) | depth 6 mm | 2 | 141.4-142 |  |
| prop_prop | high | obj:egg_1 | obj:egg_bowl | egg_whole / egg_bowl | depth 5 mm | 5 | 40-42,46-50 |  |
| prop_prop | high | obj:egg_4 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 3 | 118,124-126 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (tail_01) | depth 6 mm | 1 | 318 |  |
| rat_prop | high | obj:wok | rat:chef | prop_wok_merged / chef (thighR) | depth 6 mm | 1 | 394 |  |
| obj_no_support | high | obj:egg_1 |  |  |  | 19 | 498-534 |  |
| obj_no_support | high | obj:egg_2 |  |  |  | 19 | 498-534 |  |
| obj_no_support | high | obj:egg_3 |  |  |  | 19 | 498-534 |  |
| obj_no_support | high | obj:egg_4 |  |  |  | 19 | 498-534 |  |
| rat_prop | high | obj:tomato_3 | rat:porter_a | tom_blanched_skin / porter_a (head) | depth 6 mm | 1 | 192 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 6 mm | 1 | 290 |  |
| needle:rat_prop | high | kitchen | rat:taster | kitchen_cabinets_13 / taster (tail_11) | depth 5 mm | 3 | 254-256,296 |  |
| rat_prop | high | prop:prop_scallion_board | rat:blancher | scallion_board / blancher (tail_08) | depth 6 mm | 1 | 30 |  |
| rat_prop | high | misc:letterboard | rat:noodle_cook | ? / noodle_cook (thighL) | depth 6 mm | 1 | 42 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged / prop_pot_merged | depth 5 mm | 4 | 48-50,294-296 |  |
| rat_prop | high | obj:tomato_2 | rat:blancher | tom_blanched_skin / blancher (hips) | depth 6 mm | 1 | 158 |  |
| poke:held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets_22 / prop_pot_merged | depth 6 mm | 1 | 45.4 |  |
| held_vs_surface | high | obj:noodles | obj:pot | noodles / prop_pot_merged | depth 5 mm | 2 | 244-246 |  |
| rat_rat | high | rat:plater | rat:porter_b | plater / porter_b (shinL/tail_01) | depth 6 mm | 1 | 498 |  |
| poke:prop_prop | high | obj:egg_1 | obj:egg_bowl | egg_cracked / egg_bowl | depth 5 mm | 3 | 46-48.5 |  |
| rat_prop | high | obj:dish_greens | rat:porter_a | dish_greens / porter_a (tail_05) | depth 5 mm | 1 | 314 |  |
| rat_prop | high | prop:prop_egg_carton | rat:plater | carton_lid / plater (head) | depth 5 mm | 1 | 444 |  |
| rat_rat | high | rat:chopper | rat:porter_a | chopper / porter_a (thighL/ear_01R) | depth 5 mm | 1 | 512 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_cracked / cracker_2 (thighL) | depth 5 mm | 1 | 124 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (tail_13) | depth 5 mm | 1 | 240 |  |
| poke:held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_calyx / peeler_1 (forearmR) | depth 5 mm | 1 | 136.4 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_2 | prop_ice_bath_merged / tom_scored_skin | depth 5 mm | 1 | 62 |  |
| rat_prop | high | obj:ice_bath | rat:chopper | prop_ice_bath_merged / chopper (thighL) | depth 5 mm | 1 | 86 |  |
| held_vs_surface | high | kitchen | obj:dish_whites | kitchen_counter_1 / dish_whites | depth 5 mm | 1 | 334 |  |
| rat_prop | high | obj:wok | rat:porter_b | prop_wok_merged / porter_b (head) | depth 5 mm | 1 | 240 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_1 | recipe_card / tom_scored_skin | depth 5 mm | 1 | 62 |  |
| needle:rat_prop | high | obj:ladle | rat:plater | dyn_ladle_merged / plater (head) | depth 5 mm | 1 | 240 |  |
| held_vs_surface | high | obj:tasting_spoon | obj:tomato_2 | tasting_spoon / tom_scored_skin | depth 5 mm | 1 | 66 |  |
| rat_prop | high | obj:recipe_card | rat:peeler_1 | recipe_card / peeler_1 (thighR) | depth 5 mm | 1 | 166 |  |
| poke:rat_prop | high | obj:recipe_card | rat:cracker_1 | recipe_card / cracker_1 (ear_01R) | depth 5 mm | 2 | 173-174.5 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged / prop_pot_merged | depth 5 mm | 1 | 47.5 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (head/shinR) | depth 5 mm | 1 | 90 |  |
| held_vs_surface | high | obj:egg_bowl | obj:wok | egg_bowl / prop_wok_merged | depth 5 mm | 1 | 294 |  |
| rat_prop | high | prop:prop_scallion_board | rat:porter_a | scallion_board / porter_a (tail_03) | depth 4 mm | 1 | 316 |  |
| held_vs_surface | high | obj:bowl_1 | obj:spider | bowl_1 / dyn_spider_merged | depth 4 mm | 1 | 92 |  |
| rat_prop | high | obj:paring_knife | rat:peeler_1 | dyn_knife_merged / peeler_1 (footL) | depth 4 mm | 1 | 482 |  |
| poke:rat_prop | high | obj:sugar_jar | rat:seasoner | sugar_contents / seasoner (tail_02) | depth 4 mm | 1 | 154.5 |  |
| rat_prop | high | obj:brush | rat:blancher | brush / blancher (shinL) | depth 4 mm | 1 | 36 |  |
| needle:rat_prop | high | obj:sugar_jar | rat:seasoner | twine_coil / seasoner (tail_04) | depth 4 mm | 1 | 248 |  |
| no_support | high | rat:blancher |  |  |  | 8 | 140,488-494,502,506-508 |  |
| no_support | high | rat:porter_a |  |  |  | 2 | 4,484 |  |
| no_support | high | rat:scallion_cut |  |  |  | 2 | 502-504 |  |
| no_support | high | rat:scallion_wash |  |  |  | 2 | 504-506 |  |
| no_support | high | rat:porter_b |  |  |  | 1 | 4 |  |
| rat_stacked | high | rat:taster | rat:cracker_1 |  | dist 0.0309 m | 1 | 298 |  |
| poke:no_support | high | rat:blancher |  |  |  | 1 | 174.5 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:blancher | props_dressing_merged / blancher (ear_01L) | depth 37 mm | 124 | 0,4,24-26,60,66,76,80-82,86-88,92-94,112… |  |
| rat_prop | verify | prop:props_dressing_merged | rat:chopper | props_dressing_merged / chopper (thighL) | depth 50 mm | 105 | 56,68-70,90-96,102,118,134,166-168,204,2… |  |
| rat_prop | verify | prop:props_dressing_merged | rat:noodle_cook | props_dressing_merged / noodle_cook (shoulderL) | depth 50 mm | 44 | 2-4,8-18,22-24,28,32-38,42,54,238,244,27… |  |
| rat_prop | verify | prop:props_dressing_merged | rat:seasoner | props_dressing_merged / seasoner (tail_03) | depth 27 mm | 70 | 0-16,20-132,368,378,382,464 |  |
| prop_prop | verify | obj:bowl_1 | prop:props_dressing_merged | bowl_1 / props_dressing_merged | depth 31 mm | 33 | 470-534 |  |
| needle:rat_prop | verify | prop:props_dressing_merged | rat:seasoner | props_dressing_merged / seasoner (hips) | depth 37 mm | 22 | 258-300 |  |
| static_prop_prop | high | kitchen | prop:props_dressing_merged | kitchen_room_3 / props_dressing_merged | depth 20 mm | 5 | 0 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:porter_b | props_dressing_merged / porter_b (tail_13) | depth 50 mm | 15 | 4,24-26,278-280,292,308-318,488,496,500 |  |
| prop_prop | verify | obj:tomato_1 | prop:props_dressing_merged | tom_scored_skin / props_dressing_merged | depth 50 mm | 9 | 0-4,74-84 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:peeler_2 | props_dressing_merged / peeler_2 (forearmR) | depth 50 mm | 9 | 52-54,58,70-74,192,484,496 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:porter_a | props_dressing_merged / porter_a (hips) | depth 50 mm | 8 | 238-240,280-282,292,496,506,510 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:plater | props_dressing_merged / plater (thighR) | depth 50 mm | 7 | 416,432,460,466,496,516-518 |  |
| held_vs_surface | verify | obj:pot | prop:props_dressing_merged | prop_pot_merged / props_dressing_merged | depth 50 mm | 6 | 54-56,284,288-290,322 |  |
| held_vs_surface | verify | obj:tomato_1 | prop:props_dressing_merged | tom_scored_skin / props_dressing_merged | depth 34 mm | 4 | 62,70-72,124 |  |
| held_vs_surface | verify | obj:tomato_2 | prop:props_dressing_merged | tom_scored_skin / props_dressing_merged | depth 34 mm | 3 | 68-70,158 |  |
| poke:rat_prop | verify | prop:props_dressing_merged | rat:peeler_1 | props_dressing_merged / peeler_1 (thighR) | depth 50 mm | 3 | 152,158.4-159 |  |
| held_vs_surface | verify | obj:ladle | prop:props_dressing_merged | dyn_ladle_merged / props_dressing_merged | depth 35 mm | 1 | 432 |  |
| held_vs_surface | verify | obj:bowl_2 | prop:props_dressing_merged | bowl_2 / props_dressing_merged | depth 35 mm | 1 | 496 |  |
| poke:held_vs_surface | verify | obj:tomato_2 | prop:props_dressing_merged | tom_blanched_skin / props_dressing_merged | depth 50 mm | 1 | 159 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:peeler_1 | props_dressing_merged / peeler_1 (shinL) | depth 28 mm | 13 | 68-70,118,124,152,158,166,194,494-500,50… |  |
| held_vs_surface | verify | obj:egg_bowl | prop:props_dressing_merged | egg_bowl / props_dressing_merged | depth 30 mm | 6 | 280-288,298 |  |
| poke:rat_prop | verify | prop:props_dressing_merged | rat:blancher | props_dressing_merged / blancher (thighL) | depth 30 mm | 5 | 146.4-147,158.4,160.5-161.5 |  |
| prop_prop | verify | obj:ladle | prop:props_dressing_merged | dyn_ladle_merged / props_dressing_merged | depth 12 mm | 240 | 0-404,462-534 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:taster | props_dressing_merged / taster (spine_01) | depth 22 mm | 22 | 276-288,296-298,318,338,344-364 |  |
| needle:rat_prop | verify | prop:props_dressing_merged | rat:blancher | props_dressing_merged / blancher (tail_03) | depth 22 mm | 22 | 240,244-246,254,258-264,274-300 |  |
| poke:rat_prop | verify | kitchen | rat:noodle_cook | kitchen_wall_1 / noodle_cook (spine_01) | depth 18 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… |  |
| prop_prop | verify | obj:tomato_3 | prop:props_dressing_merged | tom_whole_skin / props_dressing_merged | depth 17 mm | 36 | 0-14,20-74 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:chef | props_dressing_merged / chef (head) | depth 18 mm | 29 | 34,42,46-50,70-72,114-116,120,128,188,19… |  |
| poke:rat_prop | verify | prop:props_dressing_merged | rat:seasoner | props_dressing_merged / seasoner (tail_03) | depth 25 mm | 5 | 45.4-48.5,152 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:scorer | props_dressing_merged / scorer (upper_armL) | depth 23 mm | 5 | 4,26,66,72,88 |  |
| prop_prop | verify | obj:tomato_2 | prop:props_dressing_merged | tom_whole_skin / props_dressing_merged | depth 24 mm | 2 | 0-2 |  |
| poke:prop_prop | verify | obj:ladle | prop:props_dressing_merged | dyn_ladle_merged / props_dressing_merged | depth 12 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… |  |
| needle:prop_prop | verify | obj:ladle | prop:props_dressing_merged | dyn_ladle_merged / props_dressing_merged | depth 12 mm | 31 | 240-300 |  |
| prop_prop | verify | obj:dish_greens | prop:props_dressing_merged | dish_greens / props_dressing_merged | depth 21 mm | 6 | 434-444 |  |
| prop_prop | verify | obj:pot | prop:props_dressing_merged | prop_pot_merged / props_dressing_merged | depth 5 mm | 119 | 0-24,320,326-534 |  |
| prop_prop | verify | obj:towel | prop:props_dressing_merged | towel / props_dressing_merged | depth 5 mm | 268 | 0-534 |  |
| prop_prop | verify | obj:egg_1 | prop:props_dressing_merged | egg_whole / props_dressing_merged | depth 18 mm | 10 | 0-16,494 |  |
| prop_prop | verify | obj:egg_2 | prop:props_dressing_merged | egg_whole / props_dressing_merged | depth 18 mm | 10 | 0-16,492 |  |
| prop_prop | verify | obj:egg_4 | prop:props_dressing_merged | egg_whole / props_dressing_merged | depth 18 mm | 10 | 0-16,492 |  |
| prop_prop | verify | obj:plate_egg | prop:props_dressing_merged | plate_egg / props_dressing_merged | depth 4 mm | 251 | 0-306,326-362,380-534 |  |
| prop_prop | verify | kitchen | obj:egg_1 | compost_bin_lid / egg_whole | depth 14 mm | 19 | 498-534 |  |
| prop_prop | verify | kitchen | obj:egg_2 | compost_bin_lid / egg_whole | depth 14 mm | 19 | 498-534 |  |
| held_vs_surface | verify | obj:compost | prop:props_dressing_merged | compost_bowl / props_dressing_merged | depth 17 mm | 4 | 492-494,504-506 |  |
| prop_prop | verify | obj:carton | prop:props_dressing_merged | carton / props_dressing_merged | depth 16 mm | 9 | 0-16 |  |
| held_vs_surface | verify | obj:tomato_3 | prop:props_dressing_merged | tom_scored_skin / props_dressing_merged | depth 17 mm | 2 | 76,92 |  |
| rat_overlap | high | rat:cracker_1 | rat:cracker_2 |  | dist 0.0369 m | 2 | 98,118 |  |
| rat_overlap | high | rat:taster | rat:cracker_1 |  | dist 0.0185 m | 2 | 372-374 |  |
| rat_overlap | high | rat:blancher | rat:chopper |  | dist 0.0302 m | 1 | 40 |  |
| rat_overlap | high | rat:taster | rat:chopper |  | dist 0.0369 m | 1 | 86 |  |
| rat_overlap | high | rat:seasoner | rat:cracker_2 |  | dist 0.0348 m | 1 | 140 |  |
| rat_overlap | high | rat:cracker_1 | rat:peeler_1 |  | dist 0.0325 m | 1 | 168 |  |
| rat_overlap | high | rat:cracker_1 | rat:porter_a |  | dist 0.0105 m | 1 | 292 |  |
| rat_overlap | high | rat:chef | rat:taster |  | dist 0.039 m | 1 | 372 |  |
| rat_overlap | high | rat:chef | rat:cracker_1 |  | dist 0.0377 m | 1 | 372 |  |
| rat_overlap | high | rat:scorer | rat:porter_a |  | dist 0.0172 m | 1 | 514 |  |
| prop_prop | verify | obj:egg_3 | prop:props_dressing_merged | egg_whole / props_dressing_merged | depth 13 mm | 10 | 0-16,492 |  |
| poke:prop_prop | verify | obj:towel | prop:props_dressing_merged | towel / props_dressing_merged | depth 5 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… |  |
| poke:prop_prop | verify | obj:plate_egg | prop:props_dressing_merged | plate_egg / props_dressing_merged | depth 4 mm | 34 | 45.4-48.5,136.4-154.5,158.4-161.5,169.4-… |  |
| needle:prop_prop | verify | obj:towel | prop:props_dressing_merged | towel / props_dressing_merged | depth 5 mm | 31 | 240-300 |  |
| needle:rat_prop | verify | prop:props_dressing_merged | rat:chopper | props_dressing_merged / chopper (tail_03) | depth 11 mm | 13 | 252,260-264,276-286,296-300 |  |
| needle:prop_prop | verify | obj:plate_egg | prop:props_dressing_merged | plate_egg / props_dressing_merged | depth 4 mm | 31 | 240-300 |  |
| held_vs_surface | verify | obj:colander | prop:props_dressing_merged | prop_colander_merged / props_dressing_merged | depth 12 mm | 2 | 328-330 |  |
| needle:rat_prop | verify | prop:props_dressing_merged | rat:cracker_1 | props_dressing_merged / cracker_1 (thighR) | depth 13 mm | 1 | 256 |  |
| needle:rat_prop | verify | prop:props_dressing_merged | rat:porter_a | props_dressing_merged / porter_a (tail_08) | depth 10 mm | 7 | 240-252 |  |
| held_vs_surface | verify | obj:oil_dish | prop:props_dressing_merged | oil_dish / props_dressing_merged | depth 12 mm | 3 | 276-278,286 |  |
| rat_prop | verify | prop:props_dressing_merged | rat:cracker_1 | props_dressing_merged / cracker_1 (head) | depth 9 mm | 8 | 64,74,292-298,392-394 |  |
| held_vs_surface | verify | obj:spider | prop:props_dressing_merged | spider_basket / props_dressing_merged | depth 10 mm | 2 | 146,182 |  |
| held_vs_surface | verify | obj:knife | prop:props_dressing_merged | dyn_knife_merged / props_dressing_merged | depth 10 mm | 1 | 26 |  |
| prop_prop | verify | obj:noodles | prop:props_dressing_merged | dyn_noodles_cooked_merged / props_dressing_merged | depth 8 mm | 3 | 288,322,328 |  |
| prop_prop | verify | obj:scallions | prop:props_dressing_merged | scal_whole_leaves / props_dressing_merged | depth 5 mm | 8 | 0-14 |  |
| held_vs_surface | verify | obj:scallions | prop:props_dressing_merged | scal_whole_leaves / props_dressing_merged | depth 7 mm | 1 | 24 |  |
| poke:prop_prop | verify | obj:tomato_3 | prop:props_dressing_merged | tom_whole_skin / props_dressing_merged | depth 6 mm | 4 | 45.4-48.5 |  |
| held_vs_surface | verify | obj:wok_spoon | prop:props_dressing_merged | spoon / props_dressing_merged | depth 6 mm | 3 | 386-390 |  |
| needle:rat_prop | verify | prop:props_dressing_merged | rat:porter_b | props_dressing_merged / porter_b (tail_14) | depth 6 mm | 3 | 280-282,298 |  |
| held_vs_surface | verify | obj:dish_whites | prop:props_dressing_merged | dish_whites / props_dressing_merged | depth 6 mm | 1 | 338 |  |
| needle:rat_prop | verify | prop:props_dressing_merged | rat:scorer | props_dressing_merged / scorer (tail_08) | depth 6 mm | 1 | 300 |  |
| poke:rat_prop | verify | prop:props_dressing_merged | rat:chef | props_dressing_merged / chef (tail_08) | depth 4 mm | 2 | 46,48.5 |  |
| poke:rat_prop | verify | prop:props_dressing_merged | rat:chopper | props_dressing_merged / chopper (toeR) | depth 5 mm | 1 | 141.4 |  |
| prop_prop | verify | obj:wok_eggs | prop:props_dressing_merged | scrambled_egg / props_dressing_merged | depth 4 mm | 1 | 322 |  |
| needle:rat_prop | verify | prop:props_dressing_merged | rat:taster | props_dressing_merged / taster (tail_13) | depth 4 mm | 1 | 300 |  |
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
