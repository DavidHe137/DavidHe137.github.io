# QA audit: integration_bcd4371_lean

- commit: `bcd4371 HEAD`, quality=low, every 2 s over 0-560 s, cams default,counter; runtime 553 s
- **FAIL**: 733 open issue groups (obj_float 3, prop_prop 58, rat_prop 281, poke:prop_prop 16, needle:held_vs_surface 2, needle:prop_prop 8, rat_float 22, needle:rat_float 1, held_vs_surface 81, poke:rat_float 2, rat_rat 63, poke:rat_prop 45, held_vs_holder 49, poke:rat_sunk 6, rat_sunk 22, poke:obj_float 1, needle:rat_prop 12, poke:rat_rat 8, poke:held_vs_holder 6, needle:rat_sunk 3, poke:held_vs_surface 13, needle:rat_rat 3, obj_no_support 4, rat_stacked 1, no_support 5, poke:rat_stacked 1, static_prop_prop 3, rat_overlap 5, poke:audit_stale_skin 4, needle:audit_stale_skin 4, zfight_hint 1); 45 allowlisted
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=252, 65 samples through the break (issues tagged scenario); pokes cracker_2x1@149 platerx1@144 scallion_washx1@154 porter_bx1@47 porter_ax1@160 scorerx1@167 cracker_1x4@178
- budget (§25a, default quality = low, 1280x800, default cam): **7.46 MB** transferred (uncompressed local server; limit 5), **259** draw calls (150), **54** programs (30), **365574** triangles (300k) → FAIL: transfer 7.46 MB > 5; draw calls 259 > 150; programs 54 > 30; triangles 365574 > 300k
  - load: [load] ms since kitchen start {"kitchen":148,"environment":196,"sky+rain+reflection":436,"posters":579,"props":709,"lean":725,"compileRoom":767,"firstRoomFrame":2374,"rats":10441,"fx":10457,"dance":10524,"compileCast":10572,"firstFrames":31442}
  - biggest: rat_anims.glb 1.45, props_lean.glb 1.31, kitchen_lean.glb 1.25, rat_dances.glb 0.69, three.core.js 0.21, rat.glb 0.17, near.webp 0.14, animation.collision.bin 0.13
- contact sheets: [default 0-152](sheet_default_01.jpg) · [default 160-312](sheet_default_02.jpg) · [default 320-472](sheet_default_03.jpg) · [default 480-552](sheet_default_04.jpg) · [counter 0-152](sheet_counter_01.jpg) · [counter 160-312](sheet_counter_02.jpg) · [counter 320-472](sheet_counter_03.jpg) · [counter 480-552](sheet_counter_04.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 908 (plus 496 hidden ones ≥ 1 cm, 1741 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | rat_float | rat:blancher | kitchen | 104-112 | 10 / 10 | 140 mm | default |  / kitchen_counter | [crop](episodes/01_rat_float_rat-blancher_kitchen_t112.jpg) |
| 2 | rat_float | rat:blancher | kitchen | 182-190 | 10 / 10 | 140 mm | default |  / kitchen_counter | [crop](episodes/02_rat_float_rat-blancher_kitchen_t190.jpg) |
| 3 | poke:rat_float | rat:blancher | kitchen | 144.4-149.4 | 10 / 7 | 140 mm | default |  / kitchen_counter | [crop](episodes/03_poke-rat_float_rat-blancher_kitchen_t149.4.jpg) |
| 4 | rat_float | rat:blancher | kitchen | 142-148 | 8 / 8 | 140 mm | default |  / kitchen_counter | [crop](episodes/04_rat_float_rat-blancher_kitchen_t148.jpg) |
| 5 | poke:rat_float | rat:blancher | kitchen | 181.4-184.5 | 8 / 5.1 | 140 mm | default |  / kitchen_counter | [crop](episodes/05_poke-rat_float_rat-blancher_kitchen_t184.5.jpg) |
| 6 | prop_prop | kitchen | obj:compost | 0-484 | 478 / 486 | 16 mm | default | kitchen_counter / compost_bowl | [crop](episodes/06_prop_prop_kitchen_obj-compost_t484.jpg) |
| 7 | prop_prop | obj:egg_bowl | obj:plating_spider | 0-252 | 254 / 254 | 19 mm | default | egg_bowl / spider_basket | [crop](episodes/07_prop_prop_obj-egg_bowl_obj-plating_spider_t252.jpg) |
| 8 | rat_float | rat:taster | obj:dish_whites | 360-374 | 16 / 16 | 66 mm | default |  | [crop](episodes/08_rat_float_rat-taster_obj-dish_whites_t374.jpg) |
| 9 | rat_float | rat:taster | kitchen | 322-336 | 14 / 16 | 67 mm | default |  / kitchen_counter | [crop](episodes/09_rat_float_rat-taster_kitchen_t336.jpg) |
| 10 | rat_float | rat:blancher | kitchen | 10-10 | 2 / 2 | 146 mm | default,counter |  / kitchen_counter | [crop](episodes/10_rat_float_rat-blancher_kitchen_t10.jpg) |
| 11 | poke:rat_sunk | rat:cracker_2 | obj:salt | 144.4-150 | 12 / 7.6 | 57 mm | default,counter |  / prop_salt_merged_MAT_atlas_2 | [crop](episodes/11_poke-rat_sunk_rat-cracker_2_obj-salt_t150.jpg) |
| 12 | rat_sunk | rat:cracker_2 | obj:salt | 142-150 | 10 / 10 | 57 mm | default,counter |  / prop_salt_merged_MAT_atlas_2 | [crop](episodes/12_rat_sunk_rat-cracker_2_obj-salt_t150.jpg) |
| 13 | rat_rat | rat:peeler_2 | rat:taster | 522-552 | 32 / 32 | 31 mm | default | peeler_2 / taster (hips/ear_01R) | [crop](episodes/13_rat_rat_rat-peeler_2_rat-taster_t542.jpg) |
| 14 | rat_float | rat:noodle_cook | kitchen | 296-296 | 2 / 2 | 120 mm | default |  / kitchen_counter | [crop](episodes/14_rat_float_rat-noodle_cook_kitchen_t296.jpg) |
| 15 | rat_float | rat:taster | kitchen | 308-312 | 6 / 6 | 67 mm | default |  / kitchen_counter | [crop](episodes/15_rat_float_rat-taster_kitchen_t312.jpg) |
| 16 | rat_prop | obj:bowl_3 | rat:porter_b | 264-282 | 10 / 20 | 50 mm | default | bowl_3 / porter_b (head) | [crop](episodes/16_rat_prop_obj-bowl_3_rat-porter_b_t272.jpg) |
| 17 | needle:prop_prop | obj:egg_bowl | obj:plating_spider | 252-312 | 62 / 62 | 19 mm | default | egg_bowl / spider_basket | [crop](episodes/17_needle-prop_prop_obj-egg_bowl_obj-plating_spider_t312.jpg) |
| 18 | needle:rat_prop | obj:oil_dish | rat:blancher | 270-310 | 34 / 42 | 26 mm | default | oil_dish / blancher (head) | [crop](episodes/18_needle-rat_prop_obj-oil_dish_rat-blancher_t310.jpg) |
| 19 | rat_rat | rat:cracker_1 | rat:cracker_2 | 124-162 | 32 / 40 | 26 mm | default,counter | cracker_1 / cracker_2 (hips/neck) | [crop](episodes/19_rat_rat_rat-cracker_1_rat-cracker_2_t144.jpg) |
| 20 | rat_float | rat:plater | kitchen | 466-466 | 2 / 2 | 98 mm | default |  / kitchen_counter | [crop](episodes/20_rat_float_rat-plater_kitchen_t466.jpg) |
| 21 | obj_float | obj:knife |  | 288-558 | 268 / 272 | 8 mm | default |  |  |
| 22 | rat_prop | obj:bowl_3 | rat:porter_b | 288-302 | 12 / 16 | 39 mm | default | bowl_3 / porter_b (ear_01L) |  |
| 23 | rat_float | rat:chef | kitchen | 302-304 | 4 / 4 | 67 mm | default |  / kitchen_counter |  |
| 24 | rat_float | rat:chopper | kitchen | 96-96 | 2 / 2 | 94 mm | default,counter |  / kitchen_counter |  |
| 25 | poke:rat_rat | rat:cracker_1 | rat:cracker_2 | 144.4-163.5 | 26 / 21.1 | 26 mm | default,counter | cracker_1 / cracker_2 (hips/neck) |  |
| 26 | rat_float | rat:scorer | kitchen | 108-110 | 2 / 4 | 90 mm | default |  / kitchen_cabinets |  |
| 27 | rat_float | rat:peeler_1 | kitchen | 76-76 | 2 / 2 | 90 mm | default |  / kitchen_counter |  |
| 28 | needle:prop_prop | kitchen | obj:compost | 252-312 | 62 / 62 | 16 mm | default | kitchen_counter / compost_bowl |  |
| 29 | rat_float | rat:blancher | kitchen | 52-62 | 4 / 12 | 62 mm | default |  / kitchen_counter |  |
| 30 | rat_prop | obj:plating_spider | rat:plater | 470-496 | 28 / 28 | 24 mm | default,counter | spider_basket / plater (forearmL) |  |
| 31 | poke:prop_prop | obj:egg_bowl | obj:plating_spider | 144.4-170.5 | 40 / 28.1 | 19 mm | default | egg_bowl / spider_basket |  |
| 32 | rat_prop | obj:bowl_2 | rat:porter_b | 268-306 | 6 / 40 | 50 mm | default,counter | bowl_2 / porter_b (head) |  |
| 33 | rat_float | rat:peeler_1 | obj:ice_bath | 74-74 | 2 / 2 | 86 mm | default |  / prop_ice_bath_merged_MAT_atlas_2 |  |
| 34 | rat_float | rat:porter_a | kitchen | 20-20 | 2 / 2 | 85 mm | default |  / kitchen_counter |  |
| 35 | rat_prop | misc:letterboard | rat:chopper | 120-252 | 134 / 134 | 10 mm | default,counter | ? / chopper (upper_armR) |  |
| 36 | rat_float | rat:plater | kitchen | 452-452 | 2 / 2 | 82 mm | default,counter |  / kitchen_counter |  |
| 37 | rat_rat | rat:scallion_cut | rat:seasoner | 502-516 | 16 / 16 | 28 mm | default,counter | scallion_cut / seasoner (thighL/hips) |  |
| 38 | rat_prop | kitchen | rat:blancher | 352-428 | 56 / 78 | 15 mm | default | kitchen_counter / blancher (forearmL) |  |
| 39 | prop_prop | kitchen | obj:compost | 516-558 | 44 / 44 | 16 mm | default | kitchen_counter / compost_bowl |  |
| 40 | rat_prop | obj:pot | rat:noodle_cook | 266-294 | 26 / 30 | 21 mm | default | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) |  |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| obj_float | high | obj:salt |  |  | gap 44 mm | 69 | 0-136 |  |
| prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 151 | 0-250,510-558 |  |
| prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 38 mm | 162 | 0-262,500-558 |  |
| prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 146 | 0-262,532-558 |  |
| rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (ear_01R) | depth 50 mm | 89 | 14-18,84,90,124-132,164-174,204-208,212-… |  |
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (head) | depth 32 mm | 135 | 6,12-18,64-70,74-80,84-92,98,114-124,130… |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (head) | depth 32 mm | 71 | 6-12,30,36,44,48-50,56,72,78,82-84,90,98… |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (forearmR) | depth 32 mm | 110 | 10-12,16-18,24,44-50,54-62,66-70,76,82-8… |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_blanched_skin | depth 32 mm | 136 | 168-172,200-204,300-558 |  |
| prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 32 mm | 151 | 0-250,510-558 |  |
| prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 228 | 0-80,88-92,130,168-172,200-558 |  |
| poke:prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (head) | depth 28 mm | 116 | 2-4,16-18,68-290 |  |
| needle:held_vs_surface | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 31 | 252-312 |  |
| needle:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 31 | 252-312 |  |
| needle:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 31 | 252-312 |  |
| poke:prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 32 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_counter | gap 146 mm | 29 | 4,10,32,52-54,58-62,86-88,104-112,124-12… |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_cabinets / peeler_1 (ear_01L) | depth 27 mm | 44 | 18-20,58-66,70,94-96,104,128,132,136,144… |  |
| needle:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 31 | 252-312 |  |
| needle:rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 250 mm | 22 | 270-312 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (head) | depth 50 mm | 20 | 268-306 |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 22 mm | 72 | 300,304-324,330,336-348,352-362,370-374,… |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_counter / dyn_spider_merged_MAT_atlas_2 | depth 46 mm | 16 | 254-256,270-272,276-280,284,288-292,300-… |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 15 | 0-14,26-38 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (head) | depth 50 mm | 14 | 264-268,272-276,280-282,288-290,294-296,… |  |
| poke:rat_float | high | rat:blancher | kitchen |  / kitchen_counter | gap 140 mm | 12 | 144.4-149.4,167.4-169.5,181.4-184.5 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 45 mm | 11 | 84-86,96,100,116-118,128,132,154,164,174 |  |
| rat_float | high | rat:taster | kitchen |  / kitchen_counter | gap 67 mm | 11 | 308-312,322,326-336,358 |  |
| rat_rat | high | rat:peeler_2 | rat:taster | peeler_2 / taster (hips/ear_01R) | depth 31 mm | 19 | 66,516,522-552,558 |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (forearmL) | depth 20 mm | 49 | 38,46,58-60,80-86,90-92,104-108,114,120-… |  |
| prop_prop | high | obj:tomato_1 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 9 | 72-84,124-126 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (hips/neck) | depth 26 mm | 30 | 26,46,60,66,86,92,98,118,124,128,132-140… |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (ear_01L) | depth 32 mm | 13 | 151.5-157.5,160.4-163.5,178.4-180.4 |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (forearmL) | depth 20 mm | 55 | 10-12,24-26,32,38,46-56,62-72,90,120,140… |  |
| prop_prop | high | obj:egg_bowl | obj:plating_spider | egg_bowl / spider_basket | depth 19 mm | 127 | 0-252 |  |
| rat_float | high | rat:porter_a | kitchen |  / kitchen_room | gap 260 mm | 8 | 8-12,20,314-316,320,336 |  |
| rat_float | high | rat:taster | obj:dish_whites |  | gap 66 mm | 8 | 360-374 |  |
| rat_prop | high | obj:plating_spider | rat:cracker_1 | spider_basket / cracker_1 (finger_4_02R) | depth 26 mm | 30 | 46,68,92-94,120,136-150,154-156,170,466-… |  |
| rat_float | high | rat:porter_b | kitchen |  / kitchen_room | gap 260 mm | 7 | 6-14,346-348 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (upper_armR) | depth 38 mm | 7 | 264-266,488-496 |  |
| rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (finger_1_02R) | depth 21 mm | 43 | 18,24-28,34-36,48-50,70,78,118,132-134,1… |  |
| poke:rat_sunk | high | rat:cracker_2 | obj:salt |  / prop_salt_merged_MAT_atlas_2 | depth 57 mm | 6 | 144.4-150 |  |
| poke:rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (spine_02) | depth 50 mm | 6 | 162.5-163.5,167.4-170.5 |  |
| rat_prop | high | obj:bowl_1 | rat:noodle_cook | bowl_1 / noodle_cook (upper_armR) | depth 50 mm | 5 | 6,14-18,484 |  |
| rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 374 mm | 5 | 30-38 |  |
| rat_float | high | rat:peeler_1 | kitchen |  / kitchen_counter | gap 110 mm | 5 | 66,76,130,166,208 |  |
| rat_prop | high | prop:prop_kettle | rat:chopper | prop_kettle_merged_MAT_atlas_2 / chopper (thighL) | depth 50 mm | 5 | 90-92,112-116 |  |
| rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 47 mm | 5 | 118,136,156,176,196 |  |
| held_vs_surface | high | obj:spider | prop:prop_kettle | dyn_spider_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 5 | 124-128,164-166 |  |
| rat_sunk | high | rat:cracker_2 | obj:salt |  / prop_salt_merged_MAT_atlas_2 | depth 57 mm | 5 | 142-150 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (spine_01) | depth 41 mm | 5 | 332-334,468,500,526 |  |
| held_vs_surface | high | kitchen | obj:wok_spoon | kitchen_counter / spoon | depth 39 mm | 5 | 378,394-400 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (ear_01R) | depth 33 mm | 5 | 100-102,138,178-180 |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (upper_armR) | depth 27 mm | 23 | 296,504-506,512-522,526-532,536-540,544-… |  |
| held_vs_surface | high | obj:pot | prop:prop_kettle | prop_pot_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 4 | 54-56,318-320 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (tail_01) | depth 50 mm | 4 | 348,416-418,426 |  |
| rat_prop | high | obj:bowl_1 | rat:chef | bowl_1 / chef (neck) | depth 50 mm | 4 | 470,476-480 |  |
| poke:obj_float | high | obj:salt |  |  | gap 44 mm | 4 | 47.4-50.5 |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (forearmL) | depth 18 mm | 54 | 2,10-12,18,24-28,36,44-46,52,60-62,76,11… |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_counter | gap 120 mm | 3 | 28,44,296 |  |
| rat_prop | high | prop:prop_kettle | rat:peeler_2 | prop_kettle_merged_MAT_atlas_2 / peeler_2 (finger_1_01L) | depth 50 mm | 3 | 68-72 |  |
| rat_float | high | rat:chopper | kitchen |  / kitchen_counter | gap 94 mm | 3 | 96,110-112 |  |
| held_vs_surface | high | obj:tomato_3 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 3 | 110-114 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (ear_01L) | depth 50 mm | 3 | 252-256 |  |
| rat_prop | high | obj:bowl_2 | rat:taster | bowl_2 / taster (head) | depth 43 mm | 3 | 466-470 |  |
| rat_sunk | high | rat:chopper | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 2 | 2,502 |  |
| rat_prop | high | obj:bowl_2 | rat:noodle_cook | bowl_2 / noodle_cook (tail_13) | depth 36 mm | 2 | 6,300 |  |
| held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 38 mm | 2 | 26-28 |  |
| rat_float | high | rat:peeler_2 | kitchen |  / kitchen_cabinets | gap 34 mm | 2 | 68,72 |  |
| rat_float | high | rat:peeler_1 | obj:ice_bath |  / prop_ice_bath_merged_MAT_atlas_2 | gap 86 mm | 2 | 74,168 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 34 mm | 2 | 90,166 |  |
| rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 50 mm | 2 | 92,98 |  |
| rat_float | high | rat:scorer | kitchen |  / kitchen_cabinets | gap 90 mm | 2 | 108-110 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (head) | depth 49 mm | 2 | 250,306 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (ear_01R) | depth 50 mm | 2 | 292-294 |  |
| rat_float | high | rat:chef | kitchen |  / kitchen_counter | gap 67 mm | 2 | 302-304 |  |
| rat_float | high | rat:plater | kitchen |  / kitchen_counter | gap 98 mm | 2 | 452,466 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_2 | bowl_1 / cracker_2 (finger_4_02L) | depth 37 mm | 2 | 466,482 |  |
| rat_prop | high | obj:bowl_3 | rat:cracker_2 | bowl_3 / cracker_2 (head) | depth 37 mm | 2 | 470,496 |  |
| rat_prop | high | obj:bowl_3 | rat:noodle_cook | bowl_3 / noodle_cook (tail_11) | depth 39 mm | 1 | 6 |  |
| rat_float | high | rat:blancher | prop:prop_fruit_bowl |  / prop_fruit_bowl_merged_FOOD_atlas_16 | gap 50 mm | 1 | 8 |  |
| rat_sunk | high | rat:scorer | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 12 |  |
| rat_float | high | rat:porter_b | prop:prop_cookbooks |  / prop_cookbooks_merged_MAT_atlas_2 | gap 52 mm | 1 | 18 |  |
| rat_sunk | high | rat:chopper | prop:prop_kettle |  / prop_kettle_merged_MAT_atlas_2 | depth 54 mm | 1 | 114 |  |
| rat_float | high | rat:scorer | obj:ice_bath |  / prop_ice_bath_merged_MAT_atlas_2 | gap 75 mm | 1 | 118 |  |
| rat_sunk | high | rat:blancher | prop:prop_kettle |  / prop_kettle_merged_MAT_atlas_2 | depth 36 mm | 1 | 170 |  |
| rat_sunk | high | rat:porter_b | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 35 mm | 1 | 312 |  |
| rat_prop | high | prop:prop_kettle | rat:porter_a | prop_kettle_merged_MAT_atlas_2 / porter_a (thighR) | depth 50 mm | 1 | 320 |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_cabinets | depth 48 mm | 1 | 330 |  |
| rat_float | high | rat:porter_b | obj:compost |  / compost_bowl | gap 43 mm | 1 | 336 |  |
| held_vs_surface | high | obj:bowl_1 | obj:dish_whites | bowl_1 / dish_whites | depth 38 mm | 1 | 348 |  |
| rat_float | high | rat:taster | obj:egg_bowl |  / egg_bowl | gap 41 mm | 1 | 356 |  |
| held_vs_surface | high | obj:bowl_2 | obj:plating_spider | bowl_2 / dyn_spider_merged_MAT_atlas_2 | depth 35 mm | 1 | 384 |  |
| prop_prop | high | kitchen | obj:noodle_clump_3 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_13 | depth 49 mm | 1 | 388 |  |
| rat_sunk | high | rat:scallion_cut | obj:bowl_1 |  | depth 37 mm | 1 | 418 |  |
| held_vs_surface | high | obj:bowl_2 | obj:dish_greens | bowl_2 / dish_greens | depth 37 mm | 1 | 438 |  |
| rat_prop | high | obj:bowl_2 | rat:seasoner | bowl_2 / seasoner (ear_01R) | depth 48 mm | 1 | 466 |  |
| held_vs_surface | high | obj:bowl_1 | obj:bowl_3 | bowl_1 / bowl_3 | depth 50 mm | 1 | 482 |  |
| poke:rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 47 mm | 1 | 155 |  |
| poke:rat_sunk | high | rat:peeler_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 163.5 |  |
| poke:rat_float | high | rat:peeler_1 | obj:ice_bath |  / prop_ice_bath_merged_ICE_cubes | gap 45 mm | 1 | 168 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (finger_1_01L) | depth 26 mm | 23 | 308-316,322-326,330-332,344-346,352-354,… |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (hips/head) | depth 27 mm | 21 | 296-306,334,356,362,368,372-374,380-382,… |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 33 mm | 2 | 68-70 |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (spine_01/head) | depth 28 mm | 17 | 2-12,518,538-550,554-558 |  |
| prop_prop | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 4 | 86-92 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 16 mm | 81 | 22,26-28,34-42,46-48,54,58-62,68-72,76-8… |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (head) | depth 32 mm | 4 | 444-446,466,518 |  |
| prop_prop | high | kitchen | obj:compost | kitchen_counter / compost_bowl | depth 16 mm | 265 | 0-484,516-558 |  |
| held_vs_holder | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (ear_01R) | depth 33 mm | 1 | 270 |  |
| poke:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 7 | 47.4-50.5,168-170.5 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (hips/ear_01L) | depth 29 mm | 12 | 298-304,314-316,324,380,386-390,396 |  |
| poke:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 3 | 168-170.5 |  |
| needle:rat_prop | high | obj:oil_dish | rat:blancher | oil_dish / blancher (head) | depth 26 mm | 20 | 270-290,294-310 |  |
| rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (head/hips) | depth 29 mm | 10 | 26-30,34-36,86-88,144,158,170 |  |
| prop_prop | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 1 | 130 |  |
| held_vs_surface | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 31 mm | 3 | 252,506-508 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (upper_armR) | depth 31 mm | 3 | 486-490 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (hips) | depth 30 mm | 6 | 298-306,392 |  |
| held_vs_holder | high | obj:colander | rat:plater | prop_colander_merged_MAT_atlas_2 / plater (spine_01) | depth 30 mm | 6 | 366-370,394-398 |  |
| rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (thighL) | depth 31 mm | 2 | 438-440 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (hips/neck) | depth 26 mm | 17 | 144.4-147.5,151.5-157.5,160.4-163.5,168-… |  |
| poke:rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 31 mm | 2 | 157.5,178.4 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (shinL) | depth 30 mm | 3 | 312-316 |  |
| rat_rat | high | rat:chopper | rat:cracker_1 | chopper / cracker_1 (head/hips) | depth 30 mm | 3 | 52,76,298 |  |
| rat_rat | high | rat:scallion_cut | rat:seasoner | scallion_cut / seasoner (thighL/hips) | depth 28 mm | 8 | 502-516 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 14 mm | 88 | 0-6,16-20,32,40-46,50,66,74-76,82-84,90,… |  |
| rat_sunk | high | rat:scallion_wash | prop:prop_dish_rack |  / prop_dish_rack_merged_MAT_atlas_2 | depth 31 mm | 1 | 506 |  |
| poke:prop_prop | high | obj:egg_bowl | obj:plating_spider | egg_bowl / spider_basket | depth 19 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| prop_prop | high | obj:tomato_2 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 30 mm | 1 | 128 |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (hips/forearmR) | depth 29 mm | 3 | 382,390,396 |  |
| rat_prop | high | obj:plate_egg | rat:scallion_cut | plate_egg / scallion_cut (hips) | depth 30 mm | 2 | 326,386 |  |
| rat_rat | high | rat:chef | rat:chopper | chef / chopper (shinR/hips) | depth 28 mm | 6 | 358,372,398-404 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 25 mm | 15 | 152-160,190-192,196-198,230-238,504 |  |
| prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 280 | 0-558 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (forearmR/hips) | depth 27 mm | 10 | 296,306,310,314-318,324,376,384,470 |  |
| needle:prop_prop | high | obj:egg_bowl | obj:plating_spider | egg_bowl / spider_basket | depth 19 mm | 31 | 252-312 |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (footL) | depth 19 mm | 32 | 4,12,50,70,116,140-142,156-158,166,176-1… |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (finger_1_02R) | depth 18 mm | 34 | 8-10,50,126,152,176,210,248-250,256-258,… |  |
| held_vs_surface | high | obj:plating_spider | obj:pot | spider_basket / prop_pot_merged_MAT_atlas_2 | depth 26 mm | 12 | 270-292 |  |
| poke:rat_prop | high | obj:plating_spider | rat:cracker_1 | spider_basket / cracker_1 (head) | depth 25 mm | 14 | 144.4-150,152.5-156.5,161,163.5,167.4,16… |  |
| rat_prop | high | obj:colander | rat:porter_a | colander_body / porter_a (hips) | depth 29 mm | 2 | 366,398 |  |
| held_vs_surface | high | kitchen | obj:tomato_1 | kitchen_counter / tom_blanched_skin | depth 28 mm | 4 | 70,130-132,142 |  |
| rat_prop | high | obj:plating_spider | rat:plater | spider_basket / plater (forearmL) | depth 24 mm | 16 | 378-380,470-496 |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 28 mm | 2 | 20-22 |  |
| rat_sunk | high | rat:noodle_cook | prop:stand_porters_group |  / stand_porter_b_merged_MAT_atlas_2 | depth 28 mm | 1 | 22 |  |
| rat_sunk | high | rat:porter_b | prop:stand_porters_group |  / stand_porter_b_merged_MAT_atlas_2 | depth 28 mm | 1 | 350 |  |
| rat_prop | high | obj:plating_spider | rat:scallion_cut | spider_basket / scallion_cut (hips) | depth 28 mm | 2 | 424-426 |  |
| rat_float | high | rat:porter_a | prop:prop_bowls |  / prop_bowls_merged_MAT_atlas_2 | gap 28 mm | 1 | 18 |  |
| prop_prop | high | obj:spider | prop:prop_kettle | spider_basket / prop_kettle_merged_MAT_atlas_2 | depth 28 mm | 1 | 200 |  |
| rat_prop | high | prop:prop_jars | rat:noodle_cook | prop_jars_merged_FOOD_atlas / noodle_cook (tail_01) | depth 28 mm | 1 | 28 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (hips/hips) | depth 28 mm | 1 | 218 |  |
| poke:rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (spine_01) | depth 26 mm | 6 | 178.4-181 |  |
| rat_sunk | high | rat:cracker_1 | obj:bowl_1 |  | depth 28 mm | 1 | 292 |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 25 mm | 9 | 412-416,424-428,438-440,454 |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (finger_1_02R) | depth 17 mm | 32 | 20,88,94,124-126,142,148,152,172,192,226… |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (upper_armL) | depth 19 mm | 27 | 16-18,24-26,32-34,40,86-88,106,144-146,1… |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (hips) | depth 27 mm | 2 | 58,298 |  |
| rat_prop | high | obj:pot | rat:scallion_wash | prop_pot_merged_MAT_atlas_2 / scallion_wash (hips) | depth 27 mm | 1 | 506 |  |
| poke:prop_prop | high | kitchen | obj:compost | kitchen_counter / compost_bowl | depth 16 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 26 mm | 5 | 151.5-156.5 |  |
| rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (hips) | depth 25 mm | 7 | 98,118,136,156,176-178,196 |  |
| rat_prop | high | prop:prop_jars | rat:porter_b | prop_jars_merged_FOOD_atlas / porter_b (tail_07) | depth 26 mm | 3 | 346-350 |  |
| rat_rat | high | rat:cracker_2 | rat:scallion_wash | cracker_2 / scallion_wash (hips/thighR) | depth 27 mm | 2 | 468,482 |  |
| rat_sunk | high | rat:blancher | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 27 mm | 1 | 24 |  |
| held_vs_surface | high | obj:egg_3 | obj:plating_spider | egg_cracked / spider_basket | depth 26 mm | 2 | 94-96 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_b | peeler_2 / porter_b (thighR/hips) | depth 26 mm | 2 | 260,470 |  |
| held_vs_holder | high | obj:oil_dish | rat:chef | oil_dish / chef (forearmR) | depth 26 mm | 2 | 296,302 |  |
| rat_prop | high | prop:prop_kettle | rat:peeler_1 | prop_kettle_merged_MAT_atlas_2 / peeler_1 (ear_01R) | depth 26 mm | 3 | 70,162,166 |  |
| prop_prop | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_MAT_atlas_2 | depth 10 mm | 69 | 0-136 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | depth 21 mm | 17 | 8-10,266-294 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (ear_01R) | depth 10 mm | 86 | 32-36,48-56,62-72,120-252,268-272,290-29… |  |
| held_vs_surface | high | obj:egg_2 | obj:plating_spider | egg_cracked / spider_basket | depth 26 mm | 2 | 68-70 |  |
| held_vs_surface | high | obj:egg_4 | obj:plating_spider | egg_cracked / spider_basket | depth 26 mm | 2 | 120-122 |  |
| poke:rat_prop | high | obj:salt | rat:cracker_2 | prop_salt_merged_MAT_atlas_2 / cracker_2 (spine_01) | depth 24 mm | 7 | 144.4-151.5 |  |
| needle:prop_prop | high | kitchen | obj:compost | kitchen_counter / compost_bowl | depth 16 mm | 31 | 252-312 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (shinR) | depth 10 mm | 51 | 62,156,182-186,200,220,230-234,242,246-2… |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (forearmL) | depth 18 mm | 24 | 36-38,50-52,212,298,328,340,344,360-362,… |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (ear_01L) | depth 25 mm | 5 | 346-350,356-358 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 6 | 206-210,216-220 |  |
| rat_prop | high | prop:prop_jars | rat:blancher | prop_jars_merged_FOOD_atlas / blancher (upper_armR) | depth 26 mm | 1 | 4 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (forearmR) | depth 14 mm | 35 | 24-26,32-34,40,68-70,86,106,112,138,144-… |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 128-132,138-140 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 166-170,176-178 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 144.4-145,151.5-152.5,157.5 |  |
| poke:held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 167.4-169.5,178.4-179 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (ear_01R) | depth 24 mm | 6 | 156.5-157.5,160.4-163.5 |  |
| prop_prop | high | obj:oil_dish | obj:wok_eggs | oil_dish / scrambled_egg | depth 20 mm | 17 | 342-374 |  |
| held_vs_surface | high | obj:colander | obj:plating_spider | colander_body / spider_basket | depth 25 mm | 2 | 374,390 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 68 | 68-80,88-104,114-128,136-142,152-160,170… |  |
| rat_prop | high | obj:plating_spider | rat:peeler_1 | spider_basket / peeler_1 (ear_01R) | depth 25 mm | 1 | 0 |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (ear_01L) | depth 25 mm | 2 | 292-294 |  |
| rat_prop | high | prop:stand_chef | rat:plater | stand_chef_merged_MAT_atlas_2 / plater (hips) | depth 25 mm | 2 | 412,430 |  |
| held_vs_surface | high | obj:egg_1 | obj:plating_spider | egg_cracked / spider_basket | depth 25 mm | 1 | 44 |  |
| held_vs_holder | high | obj:dish_whites | rat:taster | dish_whites / taster (ear_01L) | depth 25 mm | 1 | 354 |  |
| rat_float | high | rat:porter_b | prop:prop_fruit_bowl |  / prop_fruit_bowl_merged_MAT_atlas_2 | gap 25 mm | 1 | 342 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 4 | 52,182,188,194 |  |
| rat_prop | high | obj:carton | rat:cracker_1 | carton / cracker_1 (forearmL) | depth 15 mm | 33 | 30-32,80,318-320,406,410-462 |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (spine_01) | depth 24 mm | 5 | 294-300,304 |  |
| rat_sunk | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | depth 25 mm | 1 | 162 |  |
| poke:held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 4 | 160.4-163.5 |  |
| rat_rat | high | rat:porter_a | rat:scallion_wash | porter_a / scallion_wash (spine_01/finger_2_02R) | depth 20 mm | 17 | 360-362,382,386-388,400-402,414,422-424,… |  |
| needle:rat_sunk | high | rat:taster | obj:tasting_spoon |  | depth 24 mm | 5 | 276-284 |  |
| prop_prop | high | obj:dish_greens | prop:prop_mug | dish_greens / prop_mug_merged_MAT_atlas_2 | depth 23 mm | 6 | 442-452 |  |
| poke:rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (ear_01R/spine_01) | depth 24 mm | 4 | 144.4,146.5,149.4,151.5 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 3 | 4-8 |  |
| rat_rat | high | rat:blancher | rat:scorer | blancher / scorer (upper_armL/hips) | depth 24 mm | 3 | 42,88,92 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (handR) | depth 24 mm | 4 | 52,144,152,158 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 3 | 160-164 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 3 | 198-202 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 3 | 238-242 |  |
| obj_float | high | obj:knife |  |  | gap 8 mm | 147 | 0-22,288-484,488-558 |  |
| prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 261 | 0-290,304-324,342-374,386-558 |  |
| poke:held_vs_surface | high | obj:spider | prop:stand_blancher | dyn_spider_merged_MAT_atlas_2 / stand_blancher_body | depth 25 mm | 1 | 181.4 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 6-8 |  |
| held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 16-18 |  |
| poke:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| held_vs_surface | high | obj:tomato_2 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 24 mm | 2 | 76,114 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 280 | 0-558 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 8 mm | 122 | 316-558 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (spine_02) | depth 21 mm | 11 | 336,340,344-346,352-354,360,366-368,376-… |  |
| rat_float | high | rat:porter_b | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | gap 24 mm | 1 | 254 |  |
| rat_prop | high | obj:dish_whites | rat:cracker_1 | dish_whites / cracker_1 (footL) | depth 24 mm | 1 | 356 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 23 mm | 2 | 0-2 |  |
| held_vs_holder | high | obj:bowl_3 | rat:blancher | bowl_3 / blancher (upper_armL) | depth 23 mm | 2 | 524-526 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 24 mm | 1 | 200 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (spine_01) | depth 22 mm | 7 | 294-304,314 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (hips/thighR) | depth 22 mm | 6 | 378-384,468,496 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (ear_01R/spine_01) | depth 23 mm | 3 | 502-506 |  |
| rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (hips) | depth 23 mm | 2 | 24-26 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (spine_01) | depth 24 mm | 1 | 18 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (footR) | depth 22 mm | 5 | 294,378-384 |  |
| rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (hips/upper_armL) | depth 23 mm | 1 | 526 |  |
| needle:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 31 | 252-312 |  |
| rat_prop | high | obj:egg_bowl | rat:scallion_cut | egg_bowl / scallion_cut (hips) | depth 22 mm | 4 | 296,336-340 |  |
| held_vs_holder | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (finger_1_02L) | depth 22 mm | 4 | 488-492,496 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:blancher | egg_bowl / blancher (hips) | depth 23 mm | 2 | 47.4-48 |  |
| rat_prop | high | obj:oil_dish | rat:noodle_cook | oil_dish / noodle_cook (toeR) | depth 23 mm | 1 | 250 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (shinL) | depth 23 mm | 1 | 47.4 |  |
| held_vs_surface | high | kitchen | obj:egg_2 | kitchen_counter / egg_whole | depth 23 mm | 3 | 60-64 |  |
| rat_prop | high | obj:salt | rat:cracker_1 | prop_salt_merged_FOOD_atlas_6 / cracker_1 (hips) | depth 22 mm | 5 | 142-150 |  |
| poke:rat_prop | high | obj:salt | rat:cracker_1 | prop_salt_merged_FOOD_atlas_6 / cracker_1 (hips) | depth 22 mm | 5 | 144.4-149.4 |  |
| poke:held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (spine_02) | depth 22 mm | 4 | 151.5-155 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (ear_01R) | depth 22 mm | 4 | 180.4-182 |  |
| poke:prop_prop | high | obj:pot | obj:tomato_2 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 23 mm | 2 | 152.5,155 |  |
| rat_prop | high | obj:carton | rat:peeler_1 | carton / peeler_1 (hips) | depth 17 mm | 20 | 142,146-156,160,178-186,190-192,196-200,… |  |
| rat_prop | high | obj:salt | rat:cracker_2 | prop_salt_merged_MAT_atlas_2 / cracker_2 (spine_01) | depth 22 mm | 4 | 144-150 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (footR) | depth 17 mm | 18 | 104-108,468-496 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (hips) | depth 21 mm | 8 | 386-400 |  |
| rat_prop | high | obj:egg_bowl | rat:blancher | egg_bowl / blancher (hips) | depth 23 mm | 1 | 48 |  |
| rat_prop | high | prop:prop_dish_rack | rat:scallion_wash | prop_dish_rack_merged_MAT_atlas_2 / scallion_wash (hips) | depth 22 mm | 3 | 506-510 |  |
| held_vs_surface | high | kitchen | obj:egg_3 | kitchen_counter / egg_whole | depth 23 mm | 2 | 88-90 |  |
| rat_prop | high | obj:plating_spider | rat:chef | spider_basket / chef (spine_01) | depth 23 mm | 1 | 468 |  |
| rat_rat | high | rat:peeler_2 | rat:scallion_cut | peeler_2 / scallion_cut (hips/hips) | depth 22 mm | 2 | 292,454 |  |
| rat_rat | high | rat:seasoner | rat:taster | seasoner / taster (head/spine_01) | depth 22 mm | 2 | 388,466 |  |
| poke:held_vs_surface | high | obj:spider | prop:prop_kettle | dyn_spider_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 22 mm | 3 | 162.5-163.5,167.4 |  |
| held_vs_surface | high | kitchen | obj:egg_1 | kitchen_counter / egg_whole | depth 22 mm | 2 | 36-38 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (ear_01R/spine_01) | depth 22 mm | 4 | 6,18,274,288 |  |
| prop_prop | high | obj:pot | obj:tomato_1 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 23 mm | 1 | 118 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_1 | prop_garlic_merged_FOOD_atlas_6 / peeler_1 (hips) | depth 23 mm | 1 | 484 |  |
| held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged_MAT_atlas_2 / spider_basket | depth 21 mm | 6 | 118,136,154-156,176,196 |  |
| poke:rat_prop | high | obj:plating_spider | rat:seasoner | spider_basket / seasoner (tail_01) | depth 22 mm | 2 | 169.5-170.5 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_scored_skin / scorer (finger_1_02R) | depth 21 mm | 5 | 20,36,282-284,288 |  |
| held_vs_surface | high | obj:spider | prop:prop_oil | spider_basket / prop_oil_merged_MAT_atlas_2 | depth 22 mm | 1 | 84 |  |
| rat_prop | high | obj:tomato_2 | rat:scorer | tom_scored_skin / scorer (thighR) | depth 22 mm | 3 | 92,278-280 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_b_merged_MAT_atlas_2 / porter_b (shinR) | depth 14 mm | 26 | 26,32,66,106,250,350,366-368,374-376,380… |  |
| held_vs_surface | high | obj:bowl_1 | obj:plating_spider | bowl_1 / spider_basket | depth 22 mm | 2 | 376,382 |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (head/spine_01) | depth 19 mm | 10 | 54,60-62,114,142,170,256,382,388-390 |  |
| rat_sunk | high | rat:plater | kitchen |  / kitchen_cabinets | depth 22 mm | 1 | 438 |  |
| rat_prop | high | obj:plating_spider | rat:cracker_2 | spider_basket / cracker_2 (footR) | depth 21 mm | 6 | 46,66,70,94,122,376 |  |
| rat_prop | high | obj:salt | rat:peeler_1 | prop_salt_merged_FOOD_atlas_6 / peeler_1 (hips) | depth 22 mm | 1 | 66 |  |
| rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (ear_01R/hips) | depth 21 mm | 3 | 448-450,466 |  |
| held_vs_surface | high | kitchen | obj:egg_4 | kitchen_counter / egg_whole | depth 22 mm | 2 | 114-116 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_whole_skin / tom_whole_skin | depth 22 mm | 2 | 0-2 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 2 | 0-2 |  |
| held_vs_surface | high | obj:spider | obj:tomato_3 | spider_basket / tom_scored_skin | depth 22 mm | 1 | 166 |  |
| poke:rat_prop | high | obj:carton | rat:peeler_1 | carton / peeler_1 (hips) | depth 17 mm | 16 | 145-150,152.5-156.5,178.4-182,184.5 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (thighL) | depth 21 mm | 4 | 47.4-50.5 |  |
| needle:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (tail_05) | depth 15 mm | 21 | 252,274-312 |  |
| rat_prop | high | obj:wok_eggs | rat:chef | scrambled_egg / chef (hips) | depth 22 mm | 1 | 378 |  |
| prop_prop | high | obj:pot | obj:tomato_2 | prop_pot_merged_MAT_atlas_2 / tom_scored_skin | depth 21 mm | 3 | 136,154-156 |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 114 | 0-24,352,360-558 |  |
| prop_prop | high | obj:pot | obj:tomato_3 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 21 mm | 2 | 176,196 |  |
| rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (hips/tail_01) | depth 21 mm | 2 | 466,510 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (ear_01L) | depth 21 mm | 2 | 386,392 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (head) | depth 17 mm | 14 | 294-296,302-304,312-328,356 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (spine_02) | depth 19 mm | 8 | 326-334,340,376-378 |  |
| rat_prop | high | obj:dish_whites | rat:blancher | dish_whites / blancher (shinR) | depth 21 mm | 1 | 30 |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_02) | depth 20 mm | 4 | 378-384 |  |
| held_vs_surface | high | obj:tomato_1 | prop:stand_reader | tom_blanched_skin / stand_reader_merged_MAT_atlas_2 | depth 21 mm | 2 | 60,132 |  |
| poke:prop_prop | high | obj:tomato_2 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 21 mm | 1 | 163.5 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (ear_01L) | depth 19 mm | 6 | 6,10-12,18-20,284 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 3 | 80-82,96 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 3 | 106-108,122 |  |
| held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 3 | 54-56,70 |  |
| rat_rat | high | rat:chef | rat:plater | chef / plater (tail_08/spine_01) | depth 21 mm | 2 | 412,424 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_blanched_skin / peeler_2 (finger_4_02L) | depth 21 mm | 1 | 181.4 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (upper_armL) | depth 10 mm | 33 | 48-50.5,144.4-157.5,160.4-163.5,167.4-17… |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 2 | 30,44 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 15 mm | 17 | 318,408-410,416-418,424-426,430-432,436-… |  |
| prop_prop | high | obj:noodles | prop:prop_kettle | dyn_noodles_cooked_merged_FOOD_atlas_18 / prop_kettle_merged_MAT_atlas_2 | depth 20 mm | 2 | 318-320 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (hips) | depth 17 mm | 13 | 308,312-316,380,384,388-390,394,398-404 |  |
| rat_prop | high | obj:ice_bath | rat:chopper | prop_ice_bath_merged_ICE_cubes / chopper (spine_01) | depth 20 mm | 4 | 86,94,106,118 |  |
| held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_blanched_skin | depth 20 mm | 2 | 90,164 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 19 mm | 5 | 204,222-226,240 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (forearmR) | depth 18 mm | 9 | 2,6-8,14-16,20,258-260,502 |  |
| rat_prop | high | obj:oil_dish | rat:seasoner | oil_dish / seasoner (shinR) | depth 20 mm | 3 | 382,388-390 |  |
| rat_prop | high | obj:salt | rat:scorer | prop_salt_merged_FOOD_atlas_6 / scorer (hips) | depth 20 mm | 1 | 108 |  |
| rat_prop | high | prop:prop_mug | rat:plater | prop_mug_merged_MAT_atlas_2 / plater (spine_02) | depth 20 mm | 1 | 458 |  |
| poke:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (forearmL) | depth 17 mm | 10 | 47.4-49.5,149.4,151.5,167.4,180-182 |  |
| rat_prop | high | prop:prop_dish_rack | rat:noodle_cook | prop_dish_rack_merged_MAT_atlas_2 / noodle_cook (spine_01) | depth 20 mm | 2 | 6,12 |  |
| rat_rat | high | rat:scallion_cut | rat:taster | scallion_cut / taster (thighR/hips) | depth 20 mm | 2 | 406,468 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (spine_02) | depth 19 mm | 4 | 366-372 |  |
| held_vs_holder | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (finger_4_02L) | depth 20 mm | 1 | 526 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (chest) | depth 19 mm | 4 | 310-312,352,416 |  |
| rat_prop | high | prop:prop_bowls | rat:plater | prop_bowls_merged_MAT_atlas_2 / plater (spine_02) | depth 20 mm | 1 | 414 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeling_skin / peeler_2 (head) | depth 19 mm | 4 | 144.4,149.4-150,157.5 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_1 | prop_ice_bath_merged_ICE_cubes / tom_scored_skin | depth 20 mm | 2 | 64,138 |  |
| rat_prop | high | obj:ice_bath | rat:scorer | prop_ice_bath_merged_MAT_atlas_2 / scorer (hips) | depth 20 mm | 2 | 86,106 |  |
| rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (ear_01L/spine_02) | depth 18 mm | 8 | 158,188,240,468,476,518,524,530 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (forearmL) | depth 19 mm | 4 | 2,8,12,16 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (upper_armL) | depth 19 mm | 2 | 36,74 |  |
| rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (shinR/hips) | depth 19 mm | 2 | 40,484 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (forearmL) | depth 19 mm | 4 | 164,200,242,492 |  |
| held_vs_holder | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (thighL) | depth 20 mm | 1 | 320 |  |
| rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (ear_01R) | depth 20 mm | 1 | 486 |  |
| prop_prop | high | obj:carton | obj:noodles | carton / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 17 mm | 9 | 372-388 |  |
| rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (upper_armL) | depth 7 mm | 40 | 50-52,66,120,128-130,134,140-146,150-152… |  |
| rat_rat | high | rat:porter_b | rat:scorer | porter_b / scorer (hips/tail_03) | depth 20 mm | 1 | 484 |  |
| rat_rat | high | rat:chopper | rat:taster | chopper / taster (tail_03/hips) | depth 19 mm | 4 | 86,108,298,486 |  |
| rat_rat | high | rat:peeler_1 | rat:scorer | peeler_1 / scorer (head/spine_01) | depth 19 mm | 3 | 250,468,484 |  |
| prop_prop | high | obj:carton | obj:colander | carton / colander_body | depth 16 mm | 11 | 372-392 |  |
| rat_prop | high | obj:carton | rat:scallion_wash | carton / scallion_wash (hips) | depth 19 mm | 2 | 478,482 |  |
| rat_prop | high | obj:scallions | rat:peeler_1 | scal_whole_leaves / peeler_1 (spine_02) | depth 19 mm | 1 | 22 |  |
| rat_rat | high | rat:peeler_1 | rat:taster | peeler_1 / taster (spine_01/head) | depth 19 mm | 1 | 478 |  |
| poke:prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (forearmL) | depth 18 mm | 5 | 152.5,157.5,179.4-180.4 |  |
| rat_rat | high | rat:porter_a | rat:taster | porter_a / taster (head/upper_armL) | depth 19 mm | 2 | 322-324 |  |
| poke:rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (head) | depth 19 mm | 2 | 162.5-163.5 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (thighR) | depth 18 mm | 4 | 22,36-38,524 |  |
| rat_prop | high | prop:stand_porters_group | rat:peeler_1 | stand_porter_a_merged_MAT_atlas_2 / peeler_1 (spine_01) | depth 18 mm | 4 | 494-500 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:noodle_cook | prop_fruit_bowl_merged_FOOD_atlas_16 / noodle_cook (tail_01) | depth 19 mm | 2 | 32-34 |  |
| poke:held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 19 mm | 2 | 162.5-163.5 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 19 mm | 2 | 6,200 |  |
| rat_prop | high | prop:stand_porters_group | rat:plater | stand_porter_a_merged_MAT_atlas_2 / plater (hips) | depth 18 mm | 2 | 364,408 |  |
| rat_rat | high | rat:scallion_cut | rat:scallion_wash | scallion_cut / scallion_wash (spine_01/upper_armL) | depth 18 mm | 4 | 56-60,64 |  |
| rat_prop | high | obj:plating_spider | rat:seasoner | spider_basket / seasoner (head) | depth 19 mm | 1 | 170 |  |
| needle:held_vs_surface | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 9 mm | 30 | 254-312 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (tail_05) | depth 18 mm | 3 | 64,68,76 |  |
| held_vs_surface | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_halved_1_1 | depth 18 mm | 2 | 276-278 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 16 mm | 8 | 0-14 |  |
| rat_rat | high | rat:noodle_cook | rat:taster | noodle_cook / taster (spine_01/upper_armR) | depth 19 mm | 1 | 250 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| held_vs_surface | high | obj:dish_greens | obj:plating_spider | dish_greens / spider_basket | depth 19 mm | 1 | 424 |  |
| poke:rat_sunk | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | depth 19 mm | 1 | 167.4 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 3 | 0-4 |  |
| poke:held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 16 mm | 7 | 146.5-150,154.4,156.5-157.5 |  |
| rat_rat | high | rat:plater | rat:scorer | plater / scorer (spine_01/finger_4_02L) | depth 18 mm | 1 | 410 |  |
| rat_prop | high | prop:stand_ladle | rat:porter_b | stand_ladle_body / porter_b (footR) | depth 18 mm | 2 | 4,308 |  |
| held_vs_surface | high | obj:tomato_3 | prop:prop_board | tom_whole_skin / prop_board_merged_MAT_atlas_2 | depth 18 mm | 1 | 16 |  |
| rat_prop | high | obj:compost | rat:porter_b | compost_bowl / porter_b (spine_01) | depth 18 mm | 1 | 338 |  |
| needle:prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 31 | 252-312 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (upper_armL) | depth 18 mm | 3 | 18-22 |  |
| rat_prop | high | prop:prop_mug | rat:chopper | prop_mug_merged_MAT_atlas_2 / chopper (thighR) | depth 18 mm | 3 | 42,78,490 |  |
| needle:rat_rat | high | rat:blancher | rat:taster | blancher / taster (head/head) | depth 17 mm | 5 | 276-284 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (ear_01L) | depth 18 mm | 3 | 18-22 |  |
| poke:rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter / peeler_1 (finger_4_02L) | depth 16 mm | 8 | 145,152.5,163.5,167.4,169.5,180.4-182 |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (spine_02/upper_armL) | depth 17 mm | 4 | 468,496,504-506 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 15 mm | 9 | 0-16 |  |
| rat_rat | high | rat:cracker_2 | rat:scorer | cracker_2 / scorer (head/spine_02) | depth 18 mm | 2 | 74,78 |  |
| needle:rat_sunk | high | rat:blancher | obj:oil_dish |  / fill | depth 17 mm | 5 | 276-284 |  |
| held_vs_surface | high | obj:scallions | prop:prop_board | scal_whole_leaves / prop_board_merged_MAT_atlas_2 | depth 18 mm | 1 | 22 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_cut | stand_porter_a_merged_MAT_atlas_2 / scallion_cut (spine_01) | depth 18 mm | 1 | 26 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 18 mm | 1 | 164 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:seasoner | egg_bowl / seasoner (hips) | depth 18 mm | 1 | 170.5 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (upper_armR) | depth 17 mm | 3 | 18-22 |  |
| rat_prop | high | obj:dish_whites | rat:seasoner | dish_whites / seasoner (shinR) | depth 18 mm | 1 | 392 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 31 | 252-312 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 15 mm | 9 | 0-16 |  |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (head) | depth 12 mm | 18 | 290,512,518-520,526-528,532-534,540-558 |  |
| rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (shoulderR) | depth 17 mm | 2 | 388-390 |  |
| held_vs_surface | high | obj:tomato_1 | obj:tomato_2 | tom_scored_skin / tom_scored_skin | depth 17 mm | 1 | 54 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 15 mm | 9 | 0-16 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (head/head) | depth 16 mm | 5 | 364-366,398,404,470 |  |
| poke:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (ear_01R) | depth 10 mm | 22 | 47.4-50.5,144.4-150,154.4-156.5,162.5-16… |  |
| rat_sunk | high | rat:plater | prop:prop_bowls |  / prop_bowls_merged_MAT_atlas_2 | depth 17 mm | 1 | 414 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (tail_01) | depth 12 mm | 18 | 296,300-304,342,348-350,356-358,364,370-… |  |
| needle:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (tail_02) | depth 10 mm | 23 | 252,270-312 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (chest) | depth 16 mm | 4 | 138-140,152-154 |  |
| rat_prop | high | prop:prop_mug | rat:porter_a | prop_mug_merged_MAT_atlas_2 / porter_a (spine_02) | depth 17 mm | 1 | 468 |  |
| poke:held_vs_surface | high | obj:recipe_card | obj:tomato_2 | recipe_card / tom_blanched_skin | depth 17 mm | 1 | 169.5 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (spine_02/ear_01L) | depth 17 mm | 1 | 22 |  |
| needle:rat_sunk | high | rat:cracker_1 | obj:chopsticks |  / dyn_chopsticks_b | depth 17 mm | 1 | 276 |  |
| poke:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (head) | depth 16 mm | 4 | 48-50.5,170.5 |  |
| rat_rat | high | rat:chopper | rat:scallion_cut | chopper / scallion_cut (hips/tail_03) | depth 16 mm | 3 | 298,486-488 |  |
| rat_prop | high | kitchen | rat:chef | kitchen_counter / chef (forearmR) | depth 16 mm | 3 | 378,398-400 |  |
| rat_prop | high | obj:towel | rat:noodle_cook | towel / noodle_cook (spine_01) | depth 17 mm | 1 | 6 |  |
| rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 17 mm | 1 | 260 |  |
| rat_prop | high | obj:dish_whites | rat:noodle_cook | dish_whites / noodle_cook (handL) | depth 17 mm | 1 | 498 |  |
| rat_prop | high | obj:carton | rat:seasoner | carton / seasoner (forearmR) | depth 16 mm | 3 | 468-470,496 |  |
| rat_prop | high | prop:prop_egg_carton | rat:porter_a | carton_lid / porter_a (ear_01R) | depth 17 mm | 1 | 16 |  |
| rat_rat | high | rat:blancher | rat:scallion_cut | blancher / scallion_cut (hips/tail_05) | depth 17 mm | 1 | 26 |  |
| poke:rat_rat | high | rat:cracker_2 | rat:peeler_2 | cracker_2 / peeler_2 (spine_02/head) | depth 17 mm | 1 | 50.5 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (spine_02) | depth 14 mm | 10 | 270,276-284,294-298,310 |  |
| rat_prop | high | prop:stand_ladle | rat:plater | stand_ladle_body / plater (handR) | depth 16 mm | 2 | 446,450 |  |
| rat_prop | high | obj:plate_egg | rat:chef | plate_egg / chef (hips) | depth 17 mm | 1 | 378 |  |
| poke:rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (finger_4_02L) | depth 16 mm | 4 | 145,154.4,163.5,170.5 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (hips) | depth 17 mm | 1 | 370 |  |
| rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (spine_02) | depth 16 mm | 2 | 44,330 |  |
| rat_prop | high | obj:tomato_1 | rat:taster | tom_quartered_1_1 / taster (hips) | depth 16 mm | 1 | 298 |  |
| rat_prop | high | prop:prop_dish_rack | rat:porter_b | prop_dish_rack_merged_MAT_atlas_2 / porter_b (head) | depth 16 mm | 2 | 250-252 |  |
| held_vs_holder | high | obj:compost | rat:porter_a | compost_bowl / porter_a (head) | depth 13 mm | 10 | 486-492,496,504-512 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (tail_08) | depth 16 mm | 1 | 512 |  |
| held_vs_surface | high | kitchen | obj:compost | kitchen_counter / compost_bowl | depth 16 mm | 1 | 514 |  |
| rat_prop | high | prop:stand_chef | rat:chef | stand_chef_merged_MAT_atlas_2 / chef (spine_01) | depth 16 mm | 3 | 384,402-404 |  |
| rat_prop | high | obj:brush | rat:scorer | brush / scorer (thighR) | depth 16 mm | 1 | 28 |  |
| rat_sunk | high | rat:chopper | obj:ice_bath |  / prop_ice_bath_merged_MAT_atlas_2 | depth 16 mm | 1 | 118 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (chest) | depth 14 mm | 6 | 12,58-60,120,124,224 |  |
| rat_prop | high | prop:prop_garlic | rat:scorer | prop_garlic_merged_FOOD_atlas_6 / scorer (tail_01) | depth 16 mm | 1 | 290 |  |
| rat_rat | high | rat:cracker_2 | rat:scallion_cut | cracker_2 / scallion_cut (thighR/spine_02) | depth 16 mm | 1 | 426 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 15 mm | 3 | 228,236,244 |  |
| rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (shinR/thighR) | depth 16 mm | 1 | 46 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 31 | 82-84,94-102,112-118,124,132-140,150-156… |  |
| held_vs_surface | high | obj:egg_3 | obj:egg_bowl | egg_cracked / egg_bowl | depth 16 mm | 1 | 96 |  |
| held_vs_surface | high | obj:carton | obj:egg_4 | carton / egg_whole | depth 16 mm | 1 | 106 |  |
| poke:held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged_MAT_atlas_2 / spider_basket | depth 16 mm | 1 | 155 |  |
| rat_prop | high | obj:wok | rat:taster | prop_wok_merged_MAT_atlas_2 / taster (tail_01) | depth 15 mm | 2 | 350,356 |  |
| poke:rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (forearmL) | depth 15 mm | 2 | 145-146.5 |  |
| rat_rat | high | rat:scorer | rat:seasoner | scorer / seasoner (thighL/hips) | depth 16 mm | 1 | 80 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (spine_01) | depth 15 mm | 4 | 492-494,504-506 |  |
| rat_prop | high | obj:egg_bowl | rat:plater | egg_bowl / plater (spine_02) | depth 15 mm | 2 | 360,412 |  |
| rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (tail_03/spine_01) | depth 15 mm | 2 | 392,396 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_a | prop_garlic_merged_FOOD_atlas_6 / porter_a (upper_armL) | depth 15 mm | 3 | 250,508-510 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 15 mm | 3 | 354-356,394 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:blancher | tasting_spoon / blancher (thighL) | depth 15 mm | 1 | 50.5 |  |
| rat_prop | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (head) | depth 9 mm | 20 | 172-176,210,214-216,308,316,324,356,364,… |  |
| held_vs_surface | high | obj:egg_4 | obj:egg_bowl | egg_cracked / egg_bowl | depth 15 mm | 1 | 122 |  |
| rat_prop | high | obj:towel | rat:porter_b | towel / porter_b (shoulderR) | depth 15 mm | 1 | 250 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (chest/finger_3_01R) | depth 15 mm | 1 | 262 |  |
| held_vs_surface | high | obj:tomato_1 | obj:tomato_3 | tom_quartered_2_1 / tom_whole_skin | depth 15 mm | 1 | 296 |  |
| needle:rat_prop | high | prop:prop_fruit_bowl | rat:peeler_1 | prop_fruit_bowl_merged_FOOD_atlas_16 / peeler_1 (tail_14) | depth 13 mm | 7 | 278-282,294-298,310 |  |
| poke:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 19 | 151.5-157.5,160.4-161,170.5,178.4-184.5 |  |
| poke:rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (thighL) | depth 14 mm | 3 | 182-184.5 |  |
| rat_prop | high | obj:compost | rat:noodle_cook | compost_bowl / noodle_cook (spine_01) | depth 15 mm | 2 | 38,496 |  |
| rat_prop | high | obj:carton | rat:noodle_cook | carton / noodle_cook (forearmR) | depth 14 mm | 4 | 298-302,466 |  |
| rat_rat | high | rat:noodle_cook | rat:plater | noodle_cook / plater (ear_01R/head) | depth 15 mm | 2 | 0,380 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 14 mm | 4 | 256-262 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 14 mm | 3 | 184,188,194 |  |
| rat_prop | high | obj:dish_whites | rat:chef | dish_whites / chef (tail_03) | depth 15 mm | 1 | 378 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (head) | depth 14 mm | 4 | 50-52,496-498 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_01) | depth 14 mm | 3 | 306-308,312 |  |
| rat_prop | high | obj:recipe_card | rat:cracker_1 | recipe_card / cracker_1 (thighL) | depth 12 mm | 7 | 2,16-20,24,176,250 |  |
| rat_rat | high | rat:blancher | rat:peeler_1 | blancher / peeler_1 (spine_01/head) | depth 14 mm | 1 | 162 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_cracked / cracker_1 (thighL) | depth 14 mm | 2 | 40,46 |  |
| poke:held_vs_surface | high | obj:chopsticks | obj:plating_spider | dyn_chopsticks_b / spider_basket | depth 14 mm | 3 | 161,163.5,167.4 |  |
| held_vs_surface | high | obj:knife | obj:tomato_1 | dyn_knife_merged_MAT_atlas_2 / tom_quartered_0_2 | depth 14 mm | 2 | 284-286 |  |
| held_vs_surface | high | obj:egg_2 | obj:egg_bowl | egg_cracked / egg_bowl | depth 14 mm | 1 | 70 |  |
| held_vs_surface | high | obj:pot | prop:prop_fruit_bowl | prop_pot_merged_MAT_atlas_2 / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 14 mm | 1 | 342 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:chopper | tom_scored_skin / chopper (toeR) | depth 14 mm | 1 | 47.4 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_peeling_skin / peeler_2 (hips) | depth 14 mm | 3 | 188,194-196 |  |
| rat_sunk | high | rat:porter_a | obj:egg_bowl |  / egg_bowl | depth 14 mm | 1 | 322 |  |
| rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (spine_01) | depth 13 mm | 4 | 120,130-132,162 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_quartered_3_1 / chopper (head) | depth 14 mm | 2 | 296-298 |  |
| rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_b_merged_MAT_atlas_2 / noodle_cook (upper_armR) | depth 14 mm | 1 | 22 |  |
| poke:rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (head/head) | depth 14 mm | 2 | 144.4,157.5 |  |
| rat_rat | high | rat:porter_a | rat:scallion_cut | porter_a / scallion_cut (thighR/shinL) | depth 14 mm | 1 | 526 |  |
| prop_prop | high | obj:egg_3 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_MAT_atlas_ds | depth 11 mm | 9 | 0-16 |  |
| rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (thighL) | depth 13 mm | 3 | 182-186 |  |
| prop_prop | high | kitchen | obj:wok_eggs | kitchen_counter / scrambled_egg | depth 8 mm | 17 | 342-374 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 5 | 494-502 |  |
| rat_prop | high | obj:bowl_3 | rat:chopper | bowl_3 / chopper (thighL) | depth 14 mm | 1 | 490 |  |
| held_vs_holder | high | obj:wok_spoon | rat:taster | spoon / taster (shoulderR) | depth 13 mm | 2 | 386-388 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:porter_a | prop_scallion_dishes_merged_MAT_atlas_2 / porter_a (thighL) | depth 14 mm | 1 | 342 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (finger_4_02R) | depth 13 mm | 2 | 48-50 |  |
| rat_rat | high | rat:chopper | rat:peeler_2 | chopper / peeler_2 (tail_13/footL) | depth 13 mm | 2 | 258-260 |  |
| held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged_MAT_atlas_2 / prop_board_merged_MAT_atlas_2 | depth 13 mm | 3 | 26,258-260 |  |
| rat_prop | high | obj:colander | rat:peeler_1 | colander_body / peeler_1 (spine_02) | depth 13 mm | 2 | 368,396 |  |
| rat_prop | high | obj:scallions | rat:scallion_wash | scal_whole_leaves / scallion_wash (spine_01) | depth 13 mm | 1 | 28 |  |
| held_vs_surface | high | obj:oil_dish | prop:stand_chef | oil_dish / stand_chef_merged_MAT_atlas_2 | depth 13 mm | 1 | 294 |  |
| poke:rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_MAT_atlas_2 / peeler_1 (head) | depth 13 mm | 1 | 170.5 |  |
| rat_prop | high | prop:prop_scallion_board | rat:scallion_cut | scallion_board / scallion_cut (finger_1_02R) | depth 6 mm | 24 | 4,10,88,114,134-136,150,156-158,204-206,… |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 13 mm | 3 | 150,154-156 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (spine_01/finger_4_02L) | depth 13 mm | 1 | 64 |  |
| prop_prop | high | obj:egg_2 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_MAT_atlas_ds | depth 10 mm | 9 | 0-16 |  |
| held_vs_surface | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 13 mm | 2 | 492,506 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (finger_3_02R) | depth 11 mm | 6 | 8-10,154,210,436,456 |  |
| rat_prop | high | obj:carton | rat:blancher | carton / blancher (thighR) | depth 13 mm | 1 | 44 |  |
| poke:held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 13 mm | 1 | 184.5 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 13 mm | 1 | 44 |  |
| rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged_ICE_cubes / seasoner (head) | depth 13 mm | 1 | 134 |  |
| held_vs_surface | high | obj:dish_whites | obj:tasting_spoon | dish_whites / tasting_spoon | depth 13 mm | 1 | 356 |  |
| held_vs_holder | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (forearmL) | depth 12 mm | 4 | 482,486-490 |  |
| prop_prop | high | obj:pot | obj:sponge | prop_pot_merged_MAT_atlas_2 / dyn_sponge_merged_MAT_atlas_2 | depth 8 mm | 13 | 0-24 |  |
| rat_prop | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (shoulderL) | depth 11 mm | 4 | 390-392,398-400 |  |
| held_vs_surface | high | obj:carton | obj:plating_spider | carton / dyn_spider_merged_MAT_atlas_2 | depth 12 mm | 2 | 382,388 |  |
| rat_sunk | high | rat:noodle_cook | obj:compost |  / compost_contents | depth 12 mm | 1 | 38 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (shinR) | depth 12 mm | 1 | 432 |  |
| poke:held_vs_surface | high | obj:skins_1 | obj:tomato_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / tom_peeling_skin | depth 12 mm | 1 | 149.4 |  |
| poke:rat_sunk | high | rat:blancher | obj:egg_bowl |  / egg_bowl | depth 12 mm | 1 | 47.4 |  |
| rat_prop | high | prop:prop_oil | rat:scorer | prop_oil_merged_MAT_atlas_2 / scorer (hips) | depth 12 mm | 1 | 88 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (head) | depth 12 mm | 3 | 94,316,322 |  |
| rat_prop | high | obj:carton | rat:scallion_cut | carton / scallion_cut (shinL) | depth 12 mm | 3 | 348,444,520 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_MAT_atlas_2 / peeler_1 (shoulderR) | depth 10 mm | 8 | 64,124,132-136,172-174,214 |  |
| rat_prop | high | prop:prop_mug | rat:peeler_2 | prop_mug_merged_MAT_atlas_2 / peeler_2 (spine_01) | depth 12 mm | 1 | 56 |  |
| rat_prop | high | obj:ice_bath | rat:blancher | prop_ice_bath_merged_ICE_cubes / blancher (head) | depth 12 mm | 1 | 464 |  |
| rat_prop | high | prop:prop_garlic | rat:chopper | prop_garlic_merged_FOOD_atlas_6 / chopper (tail_02) | depth 12 mm | 1 | 492 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_3 | recipe_card / tom_scored_skin | depth 12 mm | 1 | 102 |  |
| rat_prop | high | obj:wok_spoon | rat:taster | spoon / taster (spine_01) | depth 12 mm | 1 | 376 |  |
| prop_prop | high | obj:noodles | prop:prop_dish_rack | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_dish_rack_merged_MAT_atlas_2 | depth 11 mm | 3 | 348,352-354 |  |
| rat_prop | high | obj:dish_greens | rat:blancher | dish_greens / blancher (tail_05) | depth 12 mm | 1 | 32 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (head) | depth 11 mm | 4 | 254-260 |  |
| poke:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 19 | 149.4-157.5,160.4-163.5,178.4-181.4 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 10 mm | 6 | 49.5-50.5,179.4-181 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 11 mm | 2 | 24-26 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (forearmR) | depth 11 mm | 2 | 144.4-145 |  |
| poke:rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (spine_01) | depth 12 mm | 1 | 155 |  |
| poke:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footR) | depth 10 mm | 6 | 155-156.5,181.4-184.5 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (shoulderL) | depth 8 mm | 11 | 16-18,24-26,40,88,106,222,248-250,338 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 11 mm | 3 | 150,156-158 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 2 | 264-266 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_13) | depth 10 mm | 5 | 32-34,268-272 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 11 mm | 2 | 226-228 |  |
| held_vs_surface | high | obj:tomato_3 | prop:stand_reader | tom_scored_skin / stand_reader_merged_MAT_atlas_2 | depth 11 mm | 1 | 102 |  |
| held_vs_surface | high | obj:carton | obj:wok_spoon | carton / spoon | depth 11 mm | 1 | 320 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (head) | depth 11 mm | 1 | 512 |  |
| needle:rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (tail_14) | depth 9 mm | 7 | 254,258-268 |  |
| poke:prop_prop | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_MAT_atlas_2 | depth 10 mm | 4 | 47.4-50.5 |  |
| held_vs_surface | high | obj:noodles | obj:pot | noodles / prop_pot_merged_MAT_atlas_2 | depth 11 mm | 1 | 266 |  |
| rat_prop | high | prop:prop_board | rat:scallion_cut | prop_board_merged_MAT_atlas_2 / scallion_cut (thighR) | depth 11 mm | 1 | 410 |  |
| needle:rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (thighR) | depth 11 mm | 2 | 256,264 |  |
| held_vs_surface | high | kitchen | obj:pot | kitchen_counter / prop_pot_merged_MAT_atlas_2 | depth 10 mm | 2 | 52,320 |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged_MAT_atlas_2 / porter_a (thighR) | depth 10 mm | 2 | 340,514 |  |
| rat_prop | high | prop:prop_kettle | rat:noodle_cook | prop_kettle_merged_MAT_atlas_2 / noodle_cook (tail_08) | depth 11 mm | 1 | 2 |  |
| rat_prop | high | prop:stand_chef | rat:seasoner | stand_chef_merged_MAT_atlas_2 / seasoner (head) | depth 11 mm | 1 | 392 |  |
| rat_prop | high | obj:wok | rat:plater | prop_wok_merged_MAT_atlas_2 / plater (spine_01) | depth 10 mm | 3 | 432,446,460 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (forearmR) | depth 10 mm | 2 | 30,92 |  |
| needle:rat_prop | high | obj:chopsticks | rat:cracker_1 | dyn_chopsticks_b / cracker_1 (shinL) | depth 9 mm | 6 | 278,282-284,290,300-302 |  |
| rat_rat | high | rat:peeler_1 | rat:scallion_cut | peeler_1 / scallion_cut (thighL/hips) | depth 11 mm | 1 | 478 |  |
| rat_prop | high | prop:prop_mug | rat:blancher | prop_mug_merged_MAT_atlas_2 / blancher (shoulderL) | depth 11 mm | 1 | 518 |  |
| poke:held_vs_surface | high | kitchen | obj:spider | kitchen_counter / spider_basket | depth 10 mm | 2 | 152.5-154.4 |  |
| held_vs_surface | high | obj:compost | prop:prop_board | compost_contents / prop_board_merged_MAT_atlas_2 | depth 10 mm | 1 | 486 |  |
| prop_prop | high | kitchen | obj:skins_2 | kitchen_counter / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 10 mm | 1 | 224 |  |
| held_vs_holder | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (head) | depth 10 mm | 1 | 264 |  |
| rat_prop | high | obj:carton | rat:plater | carton / plater (footL) | depth 10 mm | 1 | 372 |  |
| prop_prop | high | obj:colander | obj:noodle_clump_3 | colander_body / dyn_noodles_cooked_merged_FOOD_atlas_13 | depth 10 mm | 1 | 388 |  |
| needle:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (finger_4_02R) | depth 10 mm | 1 | 252 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 5 mm | 18 | 258-292 |  |
| poke:prop_prop | high | kitchen | obj:tomato_2 | kitchen_counter / tom_blanched_skin | depth 10 mm | 1 | 154.4 |  |
| needle:rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (head/head) | depth 9 mm | 4 | 278-284 |  |
| held_vs_holder | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (spine_02) | depth 10 mm | 1 | 320 |  |
| obj_no_support | high | obj:egg_1 |  |  |  | 31 | 498-558 |  |
| obj_no_support | high | obj:egg_2 |  |  |  | 31 | 498-558 |  |
| obj_no_support | high | obj:egg_3 |  |  |  | 31 | 498-558 |  |
| obj_no_support | high | obj:egg_4 |  |  |  | 31 | 498-558 |  |
| rat_prop | high | misc:posters | rat:plater | ? / plater (ear_01R) | depth 9 mm | 3 | 438-442 |  |
| poke:rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (upper_armL) | depth 5 mm | 15 | 49.5,145,149.4-150,152.5,157.5,160.4-161… |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (shinR) | depth 10 mm | 2 | 328-330 |  |
| rat_prop | high | misc:letterboard | rat:porter_a | ? / porter_a (ear_01R) | depth 10 mm | 1 | 484 |  |
| rat_rat | high | rat:peeler_1 | rat:seasoner | peeler_1 / seasoner (spine_02/ear_01L) | depth 10 mm | 1 | 134 |  |
| rat_prop | high | obj:tomato_1 | rat:blancher | tom_scored_skin / blancher (forearmL) | depth 10 mm | 1 | 90 |  |
| poke:rat_rat | high | rat:blancher | rat:taster | blancher / taster (head/shoulderL) | depth 10 mm | 1 | 50.5 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (shinL) | depth 9 mm | 1 | 224 |  |
| rat_rat | high | rat:peeler_1 | rat:plater | peeler_1 / plater (head/thighL) | depth 9 mm | 1 | 368 |  |
| held_vs_surface | high | obj:pot | obj:sponge | prop_pot_merged_MAT_atlas_2 / dyn_sponge_merged_MAT_atlas_2 | depth 9 mm | 3 | 354-358 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 9 mm | 2 | 226-228 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (hips) | depth 9 mm | 2 | 276-278 |  |
| rat_prop | high | obj:egg_1 | rat:porter_b | egg_whole / porter_b (tail_05) | depth 9 mm | 1 | 338 |  |
| rat_prop | high | obj:sponge | rat:scallion_wash | dyn_sponge_merged_MAT_atlas_2 / scallion_wash (thighL) | depth 9 mm | 1 | 506 |  |
| rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (toeR) | depth 8 mm | 3 | 8,12-14 |  |
| rat_prop | high | obj:wok_spoon | rat:noodle_cook | spoon / noodle_cook (thighL) | depth 9 mm | 1 | 258 |  |
| rat_prop | high | prop:prop_garlic | rat:plater | prop_garlic_merged_FOOD_atlas_6 / plater (toeL) | depth 9 mm | 1 | 362 |  |
| poke:rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01L) | depth 9 mm | 2 | 47.4-48 |  |
| held_vs_surface | high | obj:chopsticks | obj:tomato_1 | dyn_chopsticks_a / tom_blanched_skin | depth 9 mm | 1 | 132 |  |
| rat_prop | high | obj:carton | rat:porter_a | carton / porter_a (thighL) | depth 9 mm | 1 | 332 |  |
| rat_prop | high | obj:skins_1 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (spine_01) | depth 9 mm | 1 | 504 |  |
| held_vs_surface | high | kitchen | obj:dish_whites | kitchen_counter / dish_whites | depth 9 mm | 1 | 356 |  |
| rat_prop | high | obj:skins_3 | rat:noodle_cook | dyn_tomato_skin_merged_FOOD_atlas_24 / noodle_cook (head) | depth 9 mm | 1 | 496 |  |
| rat_prop | high | obj:skins_2 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_25 / scorer (thighL) | depth 9 mm | 1 | 504 |  |
| rat_prop | high | obj:brush | rat:blancher | brush / blancher (thighR) | depth 9 mm | 1 | 524 |  |
| poke:rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (thighR/upper_armL) | depth 9 mm | 1 | 160.4 |  |
| rat_prop | high | obj:plating_spider | rat:noodle_cook | dyn_spider_merged_MAT_atlas_2 / noodle_cook (head) | depth 8 mm | 3 | 258,406,434 |  |
| rat_prop | high | misc:letterboard | rat:noodle_cook | ? / noodle_cook (tail_01) | depth 8 mm | 2 | 42-44 |  |
| rat_prop | high | prop:prop_board | rat:peeler_1 | prop_board_merged_MAT_atlas_2 / peeler_1 (thighR) | depth 9 mm | 1 | 486 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (footL) | depth 9 mm | 1 | 49.5 |  |
| poke:rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (finger_4_02R) | depth 9 mm | 1 | 144.4 |  |
| held_vs_holder | high | obj:plate_egg | rat:taster | plate_egg / taster (shoulderR) | depth 8 mm | 1 | 382 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01L) | depth 8 mm | 2 | 46-48 |  |
| held_vs_surface | high | obj:egg_1 | obj:egg_bowl | egg_cracked / egg_bowl | depth 8 mm | 1 | 44 |  |
| rat_prop | high | obj:plating_spider | rat:blancher | spider_basket / blancher (hips) | depth 8 mm | 1 | 48 |  |
| rat_prop | high | obj:spider | rat:peeler_1 | spider_basket / peeler_1 (footR) | depth 8 mm | 1 | 72 |  |
| poke:rat_prop | high | obj:plating_spider | rat:blancher | spider_basket / blancher (hips) | depth 8 mm | 1 | 48 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 3 | 18-22 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (tail_08) | depth 8 mm | 3 | 326-330 |  |
| rat_prop | high | obj:oil_dish | rat:scallion_cut | oil_dish / scallion_cut (forearmR) | depth 8 mm | 1 | 340 |  |
| rat_prop | high | obj:skins_3 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_25 / scorer (thighL) | depth 8 mm | 1 | 504 |  |
| rat_prop | high | prop:prop_kettle | rat:scorer | prop_kettle_merged_MAT_atlas_2 / scorer (tail_08) | depth 8 mm | 2 | 92,114 |  |
| rat_prop | high | prop:prop_crock | rat:noodle_cook | prop_crock_merged_MAT_atlas_2 / noodle_cook (shinL) | depth 8 mm | 1 | 36 |  |
| held_vs_surface | high | obj:skins_1 | obj:tomato_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / tom_peeled_flesh | depth 8 mm | 1 | 156 |  |
| held_vs_surface | high | kitchen | obj:ladle | kitchen_cabinets / dyn_ladle_merged_MAT_atlas_2 | depth 8 mm | 1 | 438 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_1 | bowl_2 / peeler_1 (ear_01R) | depth 8 mm | 2 | 478,482 |  |
| poke:rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (thighR) | depth 8 mm | 1 | 50.5 |  |
| rat_prop | high | obj:egg_4 | rat:porter_a | egg_whole / porter_a (finger_4_02L) | depth 8 mm | 1 | 22 |  |
| rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (thighR/forearmL) | depth 8 mm | 1 | 94 |  |
| held_vs_surface | high | obj:bowl_3 | obj:plating_spider | bowl_3 / spider_basket | depth 8 mm | 1 | 390 |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (upper_armR) | depth 8 mm | 1 | 494 |  |
| rat_prop | high | obj:plating_spider | rat:porter_a | dyn_spider_merged_MAT_atlas_2 / porter_a (thighL) | depth 6 mm | 6 | 472-482 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_whole_skin | depth 7 mm | 3 | 274,280-282 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 7 mm | 2 | 68,120 |  |
| poke:rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_02) | depth 7 mm | 1 | 50.5 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 7 mm | 2 | 226-228 |  |
| needle:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (hips/head) | depth 7 mm | 1 | 256 |  |
| rat_prop | high | obj:oil_dish | rat:plater | oil_dish / plater (upper_armL) | depth 7 mm | 1 | 430 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_2 | prop_ice_bath_merged_MAT_atlas_2 / tom_scored_skin | depth 7 mm | 2 | 84-86 |  |
| rat_prop | high | prop:stand_blancher | rat:plater | stand_blancher_body / plater (ear_01R) | depth 7 mm | 1 | 498 |  |
| rat_prop | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (head) | depth 7 mm | 2 | 50-52 |  |
| held_vs_surface | high | kitchen | obj:plate_egg | kitchen_counter / plate_egg | depth 7 mm | 1 | 384 |  |
| held_vs_surface | high | obj:bowl_1 | obj:dish_greens | bowl_1 / dish_greens | depth 7 mm | 1 | 426 |  |
| poke:rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (shoulderL) | depth 7 mm | 1 | 146.5 |  |
| rat_prop | high | prop:prop_garlic | rat:blancher | prop_garlic_merged_FOOD_atlas_6 / blancher (footR) | depth 7 mm | 1 | 522 |  |
| rat_rat | high | rat:blancher | rat:chef | blancher / chef (tail_12/shinL) | depth 7 mm | 1 | 52 |  |
| rat_prop | high | obj:spider | rat:blancher | spider_basket / blancher (shinL) | depth 7 mm | 1 | 90 |  |
| rat_prop | high | obj:egg_3 | rat:porter_b | egg_whole / porter_b (tail_08) | depth 7 mm | 1 | 338 |  |
| rat_prop | high | obj:skins_2 | rat:noodle_cook | dyn_tomato_skin_merged_FOOD_atlas_24 / noodle_cook (head) | depth 7 mm | 1 | 496 |  |
| rat_prop | high | obj:dish_whites | rat:chopper | dish_whites / chopper (tail_08) | depth 6 mm | 2 | 386,394 |  |
| rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 7 mm | 1 | 66 |  |
| held_vs_surface | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_blanched_skin | depth 7 mm | 1 | 208 |  |
| rat_rat | high | rat:blancher | rat:seasoner | blancher / seasoner (ear_01L/forearmR) | depth 7 mm | 1 | 378 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 6 | 270-272,276,282,288,292 |  |
| rat_prop | high | obj:scallions | rat:scallion_cut | scal_whole_band / scallion_cut (spine_02) | depth 7 mm | 1 | 40 |  |
| rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_01) | depth 7 mm | 1 | 50 |  |
| prop_prop | high | obj:noodle_clump_3 | obj:noodles | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 7 mm | 1 | 388 |  |
| prop_prop | high | obj:egg_2 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 3 | 66,72-74 |  |
| prop_prop | high | obj:egg_3 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 3 | 92,98-100 |  |
| rat_prop | high | obj:ice_bath | rat:plater | prop_ice_bath_merged_MAT_atlas_2 / plater (spine_01) | depth 6 mm | 2 | 426-428 |  |
| prop_prop | high | obj:egg_1 | obj:egg_bowl | egg_cracked / egg_bowl | depth 5 mm | 5 | 40-42,46-50 |  |
| rat_prop | high | obj:colander | rat:scallion_wash | colander_body / scallion_wash (head) | depth 6 mm | 1 | 366 |  |
| poke:held_vs_surface | high | kitchen | obj:tomato_1 | kitchen_counter / tom_peeled_flesh | depth 6 mm | 1 | 163.5 |  |
| needle:rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (tail_01) | depth 6 mm | 2 | 254,268 |  |
| rat_rat | high | rat:chef | rat:noodle_cook | chef / noodle_cook (forearmL/thighR) | depth 6 mm | 1 | 498 |  |
| rat_prop | high | obj:egg_3 | rat:porter_a | egg_whole / porter_a (finger_4_02R) | depth 6 mm | 1 | 22 |  |
| rat_prop | high | obj:egg_3 | rat:blancher | egg_whole / blancher (thighR) | depth 6 mm | 1 | 44 |  |
| rat_prop | high | obj:tomato_3 | rat:scorer | tom_quartered_2_1 / scorer (thighL) | depth 6 mm | 1 | 274 |  |
| rat_prop | high | obj:egg_2 | rat:porter_b | egg_whole / porter_b (tail_07) | depth 6 mm | 1 | 338 |  |
| rat_prop | high | obj:egg_4 | rat:chopper | egg_whole / chopper (tail_11) | depth 6 mm | 1 | 290 |  |
| needle:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footL) | depth 6 mm | 1 | 266 |  |
| poke:held_vs_surface | high | obj:tomato_2 | prop:stand_reader | tom_blanched_skin / stand_reader_merged_MAT_atlas_2 | depth 6 mm | 1 | 169.5 |  |
| held_vs_holder | high | obj:plating_spider | rat:noodle_cook | dyn_spider_merged_MAT_atlas_2 / noodle_cook (head) | depth 5 mm | 3 | 254,300-302 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 6 mm | 1 | 104 |  |
| rat_prop | high | prop:prop_serving_plate | rat:cracker_1 | prop_serving_plate_merged_MAT_atlas_2 / cracker_1 (tail_14) | depth 6 mm | 1 | 316 |  |
| rat_prop | high | obj:bowl_1 | rat:taster | bowl_1 / taster (tail_03) | depth 6 mm | 1 | 466 |  |
| prop_prop | high | obj:egg_4 | obj:egg_bowl | egg_cracked / egg_bowl | depth 5 mm | 3 | 118,124-126 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (tail_05/head) | depth 6 mm | 2 | 180.4-181 |  |
| rat_prop | high | prop:prop_serving_plate | rat:taster | prop_serving_plate_merged_MAT_atlas_2 / taster (tail_10) | depth 5 mm | 2 | 298-300 |  |
| held_vs_surface | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 3 | 348,356-358 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 2 | 226-228 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_a | stand_porter_a_merged_MAT_atlas_2 / porter_a (tail_11) | depth 5 mm | 2 | 360,466 |  |
| poke:held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_blanched_skin | depth 6 mm | 1 | 167.4 |  |
| rat_prop | high | obj:tomato_3 | rat:cracker_1 | tom_blanched_skin / cracker_1 (tail_03) | depth 5 mm | 1 | 218 |  |
| rat_prop | high | obj:tasting_spoon | rat:chopper | tasting_spoon / chopper (upper_armL) | depth 5 mm | 1 | 298 |  |
| rat_prop | high | prop:prop_scallion_board | rat:porter_a | scallion_board / porter_a (footL) | depth 5 mm | 1 | 346 |  |
| rat_prop | high | obj:dish_whites | rat:plater | dish_whites / plater (forearmR) | depth 5 mm | 1 | 412 |  |
| poke:prop_prop | high | obj:egg_1 | obj:egg_bowl | egg_whole / egg_bowl | depth 5 mm | 3 | 47.4-49.5 |  |
| rat_prop | high | prop:stand_ladle | rat:porter_a | stand_ladle_body / porter_a (tail_10) | depth 5 mm | 1 | 4 |  |
| rat_prop | high | prop:prop_crock | rat:porter_b | prop_crock_merged_MAT_atlas_2 / porter_b (forearmR) | depth 5 mm | 1 | 338 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_2 | prop_ice_bath_merged_MAT_atlas_2 / peeler_2 (thighR) | depth 5 mm | 1 | 64 |  |
| held_vs_surface | high | obj:egg_bowl | obj:wok | egg_bowl / prop_wok_merged_MAT_atlas_2 | depth 5 mm | 1 | 310 |  |
| rat_prop | high | obj:egg_4 | rat:porter_b | egg_whole / porter_b (tail_08) | depth 5 mm | 1 | 338 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (head) | depth 5 mm | 1 | 169.5 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_1 | cracker_1 / peeler_1 (shinR/upper_armR) | depth 5 mm | 1 | 52 |  |
| rat_prop | high | obj:tasting_spoon | rat:plater | tasting_spoon / plater (footR) | depth 5 mm | 1 | 430 |  |
| rat_prop | high | obj:egg_2 | rat:noodle_cook | egg_whole / noodle_cook (head) | depth 5 mm | 1 | 496 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_1 | egg_whole / cracker_1 (tail_11) | depth 5 mm | 1 | 30 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_whole / cracker_2 (toeL) | depth 5 mm | 1 | 94 |  |
| held_vs_surface | high | kitchen | obj:knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 5 mm | 1 | 258 |  |
| held_vs_surface | high | obj:compost | prop:prop_garlic | compost_bowl / prop_garlic_merged_FOOD_atlas_6 | depth 5 mm | 1 | 506 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_1 | bowl_3 / peeler_1 (tail_11) | depth 5 mm | 1 | 512 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_MAT_atlas_2 / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 1 | 49.5 |  |
| rat_prop | high | obj:recipe_card | rat:blancher | recipe_card / blancher (chest) | depth 5 mm | 1 | 20 |  |
| rat_prop | high | obj:egg_2 | rat:chopper | egg_whole / chopper (tail_14) | depth 5 mm | 1 | 290 |  |
| held_vs_surface | high | obj:egg_bowl | obj:plate_egg | egg_bowl / plate_egg | depth 5 mm | 1 | 314 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_MAT_atlas_2 / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 1 | 324 |  |
| rat_prop | high | prop:prop_serving_plate | rat:seasoner | prop_serving_plate_merged_MAT_atlas_2 / seasoner (tail_14) | depth 5 mm | 1 | 388 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:scallion_cut | prop_scallion_dishes_merged_MAT_atlas_2 / scallion_cut (head) | depth 5 mm | 1 | 52 |  |
| rat_prop | high | prop:prop_kettle | rat:plater | prop_kettle_merged_MAT_atlas_2 / plater (tail_14) | depth 5 mm | 1 | 360 |  |
| rat_prop | high | obj:egg_1 | rat:noodle_cook | egg_whole / noodle_cook (neck) | depth 5 mm | 1 | 496 |  |
| needle:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (tail_04) | depth 5 mm | 1 | 252 |  |
| rat_prop | high | obj:brush | rat:porter_a | brush / porter_a (shinR) | depth 5 mm | 1 | 338 |  |
| rat_rat | high | rat:cracker_2 | rat:plater | cracker_2 / plater (tail_03/thighR) | depth 5 mm | 1 | 386 |  |
| rat_prop | high | prop:stand_reader | rat:cracker_2 | stand_reader_merged_MAT_atlas_2 / cracker_2 (upper_armL) | depth 4 mm | 1 | 38 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_2 | recipe_card / tom_scored_skin | depth 4 mm | 1 | 82 |  |
| rat_prop | high | obj:salt | rat:porter_b | prop_salt_merged_FOOD_atlas_6 / porter_b (shinR) | depth 4 mm | 1 | 330 |  |
| rat_prop | high | obj:egg_bowl | rat:seasoner | egg_bowl / seasoner (tail_10) | depth 4 mm | 1 | 392 |  |
| held_vs_surface | high | obj:egg_bowl | prop:stand_chef | egg_bowl / stand_chef_merged_MAT_atlas_2 | depth 4 mm | 1 | 300 |  |
| rat_prop | high | obj:pot | rat:cracker_1 | prop_pot_merged_MAT_atlas_2 / cracker_1 (ear_01L) | depth 4 mm | 1 | 322 |  |
| rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (toeL) | depth 4 mm | 1 | 116 |  |
| held_vs_surface | high | misc:letterboard | obj:compost | ? / compost_bowl | depth 4 mm | 1 | 514 |  |
| poke:held_vs_surface | high | obj:spider | obj:tomato_3 | dyn_spider_merged_MAT_atlas_2 / tom_scored_skin | depth 4 mm | 1 | 156.5 |  |
| rat_rat | high | rat:blancher | rat:plater | blancher / plater (tail_08/footR) | depth 4 mm | 1 | 152 |  |
| rat_prop | high | obj:pot | rat:scallion_cut | prop_pot_merged_MAT_atlas_2 / scallion_cut (ear_01R) | depth 4 mm | 1 | 324 |  |
| poke:rat_rat | high | rat:peeler_1 | rat:seasoner | peeler_1 / seasoner (thighR/tail_05) | depth 4 mm | 1 | 161 |  |
| rat_prop | high | obj:noodles | rat:scallion_cut | noodles / scallion_cut (tail_11) | depth 4 mm | 1 | 8 |  |
| rat_stacked | high | rat:taster | rat:cracker_1 |  | dist 0.0309 m | 2 | 314-316 |  |
| no_support | high | rat:porter_a |  |  |  | 1 | 4 |  |
| no_support | high | rat:porter_b |  |  |  | 1 | 4 |  |
| no_support | high | rat:noodle_cook |  |  |  | 1 | 60 |  |
| no_support | high | rat:chopper |  |  |  | 1 | 88 |  |
| no_support | high | rat:blancher |  |  |  | 1 | 192 |  |
| poke:rat_stacked | high | rat:scallion_wash | rat:porter_b |  | dist 0.0384 m | 1 | 50.5 |  |
| static_prop_prop | high | kitchen | prop:prop_shelf_dressing | kitchen_cabinets / prop_shelf_dressing_merged_FOOD_atlas_ds_8 | depth 18 mm | 3 | 0 |  |
| rat_prop | verify | kitchen | rat:porter_a | fridge_door_l / porter_a (ear_01L) | depth 17 mm | 69 | 6-12,24-26,30-32,38,52,58-60,64-66,72-74… |  |
| static_prop_prop | high | kitchen | prop:prop_basil | kitchen_wall / prop_basil_merged_FOOD_atlas_ds_8 | depth 12 mm | 2 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_rainwear | kitchen_wall / prop_rainwear_merged_MAT_atlas_2 | depth 12 mm | 1 | 0 |  |
| prop_prop | verify | kitchen | obj:egg_1 | compost_bin_lid / egg_whole | depth 13 mm | 31 | 498-558 |  |
| prop_prop | verify | kitchen | obj:egg_2 | compost_bin_lid / egg_whole | depth 13 mm | 31 | 498-558 |  |
| prop_prop | verify | kitchen | obj:egg_3 | compost_bin_lid / egg_whole | depth 13 mm | 31 | 498-558 |  |
| prop_prop | verify | kitchen | obj:egg_4 | compost_bin_lid / egg_whole | depth 13 mm | 31 | 498-558 |  |
| rat_overlap | high | rat:blancher | rat:chopper |  | dist 0.0307 m | 1 | 40 |  |
| rat_overlap | high | rat:cracker_1 | rat:cracker_2 |  | dist 0.0283 m | 1 | 118 |  |
| rat_overlap | high | rat:taster | rat:noodle_cook |  | dist 0.036 m | 1 | 250 |  |
| rat_overlap | high | rat:cracker_1 | rat:scallion_cut |  | dist 0.0381 m | 1 | 334 |  |
| rat_overlap | high | rat:chef | rat:chopper |  | dist 0.0389 m | 1 | 402 |  |
| poke:audit_stale_skin | high | rat:scallion_wash |  |  | dist 1.7279 m | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:audit_stale_skin | high | rat:scallion_cut |  |  | dist 1.5043 m | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:audit_stale_skin | high | rat:porter_a |  |  | dist 1.0497 m | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:audit_stale_skin | high | rat:porter_b |  |  | dist 1.5352 m | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| needle:audit_stale_skin | high | rat:scallion_wash |  |  | dist 1.6323 m | 31 | 252-312 |  |
| needle:audit_stale_skin | high | rat:scallion_cut |  |  | dist 1.2772 m | 31 | 252-312 |  |
| needle:audit_stale_skin | high | rat:porter_a |  |  | dist 1.335 m | 31 | 252-312 |  |
| needle:audit_stale_skin | high | rat:porter_b |  |  | dist 1.5489 m | 31 | 252-312 |  |
| zfight_hint | high | kitchen | prop:prop_cookbooks | kitchen_room / prop_cookbooks_merged_MAT_atlas_2 |  | 1 | undefined |  |

## Allowlisted
- prop_prop obj:tomato_1 / obj:tomato_2: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (130)
- prop_prop obj:tomato_2 / obj:tomato_3: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (130)
- prop_prop obj:tomato_1 / obj:tomato_3: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (130)
- prop_prop obj:egg_2 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (133)
- prop_prop obj:egg_1 / obj:egg_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (211)
- prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (197)
- prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (184)
- prop_prop obj:egg_2 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (134)
- prop_prop obj:egg_3 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (133)
- prop_prop obj:egg_1 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (133)
- prop_prop obj:egg_2 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (133)
- prop_prop obj:egg_1 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (133)
- needle:prop_prop obj:egg_2 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_3 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (134)
- needle:prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- poke:prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- poke:prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- needle:prop_prop obj:egg_2 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (133)
- prop_prop obj:egg_2 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (197)
- prop_prop obj:egg_3 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (184)
- needle:prop_prop obj:egg_3 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_3 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (134)
- needle:prop_prop obj:egg_1 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_2 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_4 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (133)
- needle:prop_prop obj:egg_1 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_1 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (184)
- prop_prop obj:skins_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (164)
- needle:prop_prop obj:egg_3 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_4 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (134)
- needle:prop_prop obj:egg_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_1 / obj:egg_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_2 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_3 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- poke:prop_prop obj:egg_1 / obj:egg_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- poke:prop_prop obj:egg_2 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- poke:prop_prop obj:egg_3 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- needle:prop_prop obj:egg_3 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_1 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_4 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- poke:prop_prop obj:egg_1 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- needle:prop_prop obj:skins_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_4 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
