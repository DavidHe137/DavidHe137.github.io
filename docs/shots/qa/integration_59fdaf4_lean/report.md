# QA audit: integration_59fdaf4_lean

- commit: `59fdaf4 HEAD`, quality=low, every 2 s over 0-600 s, cams default,counter; runtime 545 s
- **FAIL**: 738 open issue groups (obj_float 2, prop_prop 61, rat_prop 284, flicker 1, poke:obj_float 1, poke:prop_prop 16, needle:obj_float 1, needle:prop_prop 10, needle:held_vs_surface 1, needle:rat_float 1, needle:rat_prop 9, rat_float 15, needle:rat_sunk 2, poke:rat_prop 40, held_vs_surface 79, rat_rat 60, rat_sunk 36, poke:rat_float 2, poke:rat_sunk 4, poke:held_vs_surface 14, held_vs_holder 53, poke:held_vs_holder 6, needle:rat_rat 6, poke:rat_rat 4, obj_no_support 4, no_support 7, rat_stacked 2, static_prop_prop 3, rat_overlap 6, poke:audit_stale_skin 4, needle:audit_stale_skin 3, zfight_hint 1); 47 allowlisted
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=270, 65 samples through the break (issues tagged scenario); pokes cracker_2x1@161 platerx1@155 scallion_washx1@166 porter_bx1@50 porter_ax1@173 scorerx1@180 cracker_1x4@193
- budget (§25a, default quality = low, 1280x800, default cam): **7.47 MB** transferred (uncompressed local server; limit 5), **253** draw calls (150), **54** programs (30), **362790** triangles (300k) → FAIL: transfer 7.47 MB > 5; draw calls 253 > 150; programs 54 > 30; triangles 362790 > 300k
  - load: [load] ms since kitchen start {"kitchen":135,"environment":178,"sky+rain+reflection":445,"posters":589,"props":718,"lean":736,"compileRoom":791,"firstRoomFrame":2049,"rats":7623,"fx":7640,"dance":7694,"compileCast":7733,"firstFrames":25461}
  - biggest: rat_anims.glb 1.45, props_lean.glb 1.31, kitchen_lean.glb 1.25, rat_dances.glb 0.69, three.core.js 0.21, rat.glb 0.17, near.webp 0.14, animation.collision.bin 0.13
- contact sheets: [default 0-152](sheet_default_01.jpg) · [default 160-312](sheet_default_02.jpg) · [default 320-472](sheet_default_03.jpg) · [default 480-592](sheet_default_04.jpg) · [counter 0-152](sheet_counter_01.jpg) · [counter 160-312](sheet_counter_02.jpg) · [counter 320-472](sheet_counter_03.jpg) · [counter 480-592](sheet_counter_04.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 835 (plus 605 hidden ones ≥ 1 cm, 1862 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | needle:held_vs_surface | kitchen | obj:knife | 272-330 | 60 / 60 | 48 mm | default,counter | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | [crop](episodes/01_needle-held_vs_surface_kitchen_obj-knife_t330.jpg) |
| 2 | needle:rat_sunk | rat:peeler_2 | obj:bowl_1 | 304-330 | 28 / 28 | 33 mm | default,counter |  | [crop](episodes/02_needle-rat_sunk_rat-peeler_2_obj-bowl_1_t330.jpg) |
| 3 | rat_float | rat:blancher | kitchen | 10-10 | 2 / 2 | 100 mm | default,counter |  / kitchen_counter | [crop](episodes/03_rat_float_rat-blancher_kitchen_t10.jpg) |
| 4 | prop_prop | obj:bowl_3 | obj:plating_spider | 296-314 | 20 / 20 | 31 mm | default | bowl_3 / dyn_spider_merged_MAT_atlas_2 | [crop](episodes/04_prop_prop_obj-bowl_3_obj-plating_spider_t314.jpg) |
| 5 | rat_float | rat:chopper | kitchen | 96-96 | 2 / 2 | 94 mm | default,counter |  / kitchen_counter | [crop](episodes/05_rat_float_rat-chopper_kitchen_t96.jpg) |
| 6 | rat_prop | obj:bowl_1 | rat:chef | 514-520 | 8 / 8 | 46 mm | default | bowl_1 / chef (thighL) | [crop](episodes/06_rat_prop_obj-bowl_1_rat-chef_t516.jpg) |
| 7 | rat_float | rat:peeler_1 | kitchen | 72-72 | 2 / 2 | 90 mm | default |  / kitchen_cabinets | [crop](episodes/07_rat_float_rat-peeler_1_kitchen_t72.jpg) |
| 8 | rat_float | rat:plater | kitchen | 506-506 | 2 / 2 | 89 mm | default |  / kitchen_cabinets | [crop](episodes/08_rat_float_rat-plater_kitchen_t506.jpg) |
| 9 | rat_float | rat:blancher | kitchen | 52-62 | 4 / 12 | 62 mm | default |  / kitchen_counter | [crop](episodes/09_rat_float_rat-blancher_kitchen_t52.jpg) |
| 10 | rat_float | rat:blancher | kitchen | 84-88 | 6 / 6 | 51 mm | default |  / kitchen_cabinets | [crop](episodes/10_rat_float_rat-blancher_kitchen_t88.jpg) |
| 11 | needle:rat_prop | obj:oil_dish | rat:blancher | 304-328 | 22 / 26 | 26 mm | default | oil_dish / blancher (head) | [crop](episodes/11_needle-rat_prop_obj-oil_dish_rat-blancher_t328.jpg) |
| 12 | rat_rat | rat:scallion_cut | rat:taster | 408-446 | 36 / 40 | 20 mm | default | scallion_cut / taster (thighR/hips) | [crop](episodes/12_rat_rat_rat-scallion_cut_rat-taster_t446.jpg) |
| 13 | rat_prop | misc:letterboard | rat:chopper | 118-250 | 134 / 134 | 10 mm | default,counter | ? / chopper (footR) | [crop](episodes/13_rat_prop_misc-letterboard_rat-chopper_t220.jpg) |
| 14 | rat_prop | obj:plating_spider | rat:plater | 510-534 | 26 / 26 | 23 mm | default,counter | spider_basket / plater (forearmL) | [crop](episodes/14_rat_prop_obj-plating_spider_rat-plater_t516.jpg) |
| 15 | rat_rat | rat:scallion_cut | rat:seasoner | 552-566 | 16 / 16 | 28 mm | default,counter | scallion_cut / seasoner (thighL/hips) | [crop](episodes/15_rat_rat_rat-scallion_cut_rat-seasoner_t558.jpg) |
| 16 | rat_float | rat:plater | kitchen | 490-492 | 4 / 4 | 57 mm | default |  / kitchen_cabinets | [crop](episodes/16_rat_float_rat-plater_kitchen_t490.jpg) |
| 17 | rat_prop | obj:bowl_2 | rat:plater | 434-438 | 4 / 6 | 50 mm | default | bowl_2 / plater (head) | [crop](episodes/17_rat_prop_obj-bowl_2_rat-plater_t438.jpg) |
| 18 | rat_prop | obj:pot | rat:noodle_cook | 310-338 | 22 / 30 | 21 mm | default | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | [crop](episodes/18_rat_prop_obj-pot_rat-noodle_cook_t328.jpg) |
| 19 | rat_prop | obj:plating_spider | rat:cracker_1 | 506-534 | 30 / 30 | 18 mm | default | dyn_spider_merged_MAT_atlas_2 / cracker_1 (spine_01) | [crop](episodes/19_rat_prop_obj-plating_spider_rat-cracker_1_t522.jpg) |
| 20 | rat_float | rat:noodle_cook | kitchen | 44-44 | 2 / 2 | 68 mm | default |  / kitchen_counter | [crop](episodes/20_rat_float_rat-noodle_cook_kitchen_t44.jpg) |
| 21 | poke:rat_float | rat:blancher | kitchen | 52.5-53.5 | 2 / 3 | 67 mm | default |  / kitchen_counter |  |
| 22 | rat_prop | obj:carton | rat:cracker_1 | 412-504 | 70 / 94 | 10 mm | default,counter | carton / cracker_1 (thighR) |  |
| 23 | rat_sunk | rat:plater | obj:plating_spider | 422-422 | 2 / 2 | 59 mm | default |  / dyn_spider_merged_MAT_atlas_2 |  |
| 24 | rat_sunk | rat:scorer | misc:letterboard | 290-290 | 2 / 2 | 57 mm | counter |  |  |
| 25 | rat_prop | prop:prop_serving_plate | rat:chef | 392-406 | 16 / 16 | 20 mm | default | prop_serving_plate_merged_MAT_atlas_2 / chef (hips) |  |
| 26 | rat_rat | rat:cracker_1 | rat:taster | 400-410 | 12 / 12 | 21 mm | default | cracker_1 / taster (hips/upper_armR) |  |
| 27 | rat_sunk | rat:porter_b | kitchen | 368-368 | 2 / 2 | 51 mm | default |  / kitchen_cabinets |  |
| 28 | rat_prop | obj:bowl_2 | rat:plater | 406-406 | 2 / 2 | 49 mm | counter | bowl_2 / plater (head) |  |
| 29 | rat_rat | rat:cracker_1 | rat:scallion_cut | 400-408 | 8 / 10 | 24 mm | default | cracker_1 / scallion_cut (hips/ear_01R) |  |
| 30 | poke:rat_sunk | rat:noodle_cook | kitchen | 51-51 | 2 / 2 | 48 mm | default |  / kitchen_cabinets |  |
| 31 | rat_float | rat:scorer | kitchen | 116-116 | 2 / 2 | 47 mm | default |  / kitchen_cabinets |  |
| 32 | rat_prop | obj:bowl_1 | rat:chef | 508-508 | 2 / 2 | 47 mm | default | bowl_1 / chef (head) |  |
| 33 | needle:rat_sunk | rat:peeler_2 | obj:bowl_1 | 290-292 | 4 / 4 | 33 mm | default,counter |  |  |
| 34 | rat_prop | kitchen | rat:cracker_1 | 458-474 | 14 / 18 | 18 mm | default,counter | kitchen_counter / cracker_1 (forearmL) |  |
| 35 | rat_sunk | rat:peeler_2 | kitchen | 542-542 | 2 / 2 | 46 mm | default |  / kitchen_counter |  |
| 36 | rat_rat | rat:scallion_cut | rat:seasoner | 540-546 | 6 / 8 | 26 mm | default,counter | scallion_cut / seasoner (hips/upper_armR) |  |
| 37 | needle:rat_rat | rat:porter_a | rat:porter_b | 282-290 | 8 / 10 | 22 mm | default,counter | porter_a / porter_b (upper_armR/hips) |  |
| 38 | poke:rat_prop | misc:letterboard | rat:chopper | 155.4-183.5 | 40 / 30.1 | 10 mm | default,counter | ? / chopper (footR) |  |
| 39 | held_vs_surface | kitchen | obj:knife | 254-258 | 4 / 6 | 31 mm | default | kitchen_counter / dyn_knife_merged_MAT_atlas_2 |  |
| 40 | needle:rat_prop | obj:oil_dish | rat:blancher | 288-292 | 6 / 6 | 25 mm | default | oil_dish / blancher (upper_armR) |  |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| obj_float | high | obj:salt |  |  | gap 44 mm | 292 | 0-136,154-598 |  |
| prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 152 | 0-252,550-598 |  |
| prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 167 | 0-272,540-598 |  |
| prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 146 | 0-272,582-598 |  |
| rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (tail_01) | depth 50 mm | 109 | 14-18,82,88,124-130,162-172,204-212,218-… |  |
| flicker |  | cam:default | live |  | 1 outliers | 1 | 300 |  |
| rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (thighL) | depth 33 mm | 87 | 2,6-12,24-26,30-32,38,58-60,64-66,72-74,… |  |
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (ear_01L) | depth 32 mm | 127 | 6,10-18,64-90,96-98,114-122,132-134,152-… |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (forearmR) | depth 32 mm | 104 | 10-12,16-18,24,44-50,54-62,66-70,76,82-8… |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_blanched_skin | depth 32 mm | 152 | 168-170,202,302-598 |  |
| prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 32 mm | 152 | 0-252,550-598 |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_cabinets / peeler_1 (ear_01L) | depth 32 mm | 48 | 18,58-64,76,86-88,94,102,124-128,134,142… |  |
| prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 247 | 0-78,86-90,120,128,158,168-170,202-598 |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (finger_2_02R) | depth 37 mm | 38 | 16-18,94,100-102,140,144,184,188,208,216… |  |
| poke:obj_float | high | obj:salt |  |  | gap 44 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (head) | depth 28 mm | 116 | 2-4,16-18,70-292 |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (forearmL) | depth 27 mm | 61 | 12,34,48-56,62-70,90,94,132,140,148-150,… |  |
| needle:obj_float | high | obj:salt |  |  | gap 44 mm | 31 | 270-330 |  |
| needle:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 31 | 270-330 |  |
| needle:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 31 | 270-330 |  |
| needle:held_vs_surface | high | kitchen | obj:knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 48 mm | 30 | 272-330 |  |
| poke:prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 32 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| needle:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 31 | 270-330 |  |
| needle:rat_float | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | gap 35 mm | 22 | 288-330 |  |
| needle:rat_prop | high | obj:bowl_1 | rat:peeler_2 | bowl_1 / peeler_2 (tail_01) | depth 44 mm | 21 | 290-330 |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_counter | gap 100 mm | 18 | 4,10,32,52-54,58-62,84-88,122-126,132,16… |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 22 mm | 89 | 300-302,306-310,314-342,346-398,404-408,… |  |
| needle:rat_sunk | high | rat:peeler_2 | obj:bowl_1 |  | depth 33 mm | 16 | 290-292,304-330 |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 15 | 0-14,26-38 |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (ear_01L) | depth 32 mm | 19 | 155.4-158.5,161.4-162,173.4,175.5-176.5,… |  |
| rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (upper_armL) | depth 21 mm | 56 | 18,24-28,34-36,48-50,70,78,118,132-134,1… |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (finger_1_02R) | depth 20 mm | 86 | 2,10-12,18,24-28,36,44-46,52,60-62,76,96… |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 32 mm | 15 | 84,94-96,114,130-136,152,156,166,176-178… |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (hips/head) | depth 30 mm | 20 | 2-12,272,354,560-562,572-574,580-586,590… |  |
| rat_float | high | rat:porter_b | kitchen |  / kitchen_room | gap 260 mm | 8 | 6-14,248,394,506 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 8 | 72-84,120 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (hips) | depth 46 mm | 8 | 272,276-280,290,378,540,576 |  |
| poke:rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (spine_02) | depth 50 mm | 8 | 161.4-169.5 |  |
| rat_float | high | rat:porter_a | kitchen |  / kitchen_room | gap 260 mm | 7 | 8-12,20,358-360,364 |  |
| rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 53 mm | 7 | 82,90,96,118,134,194,202 |  |
| rat_prop | high | prop:prop_kettle | rat:chopper | prop_kettle_merged_MAT_atlas_2 / chopper (thighL) | depth 50 mm | 7 | 88-92,110-116 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (thighL) | depth 41 mm | 7 | 406,426,430-432,440-442,498 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (thighR) | depth 19 mm | 82 | 22,26-30,34-42,46-48,54,58-62,68-72,76-8… |  |
| rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 374 mm | 6 | 30-38,56 |  |
| poke:rat_float | high | rat:blancher | kitchen |  / kitchen_counter | gap 67 mm | 6 | 52.5-53.5,164.5-168.5 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (hips/head) | depth 28 mm | 21 | 300-310,326,340,356,362,366-368,374,380,… |  |
| prop_prop | high | obj:bowl_3 | obj:plating_spider | bowl_3 / dyn_spider_merged_MAT_atlas_2 | depth 31 mm | 12 | 296-314,340-342 |  |
| rat_prop | high | obj:bowl_1 | rat:noodle_cook | bowl_1 / noodle_cook (hips) | depth 45 mm | 5 | 6,14-18,524 |  |
| held_vs_surface | high | obj:pot | prop:prop_kettle | prop_pot_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 5 | 54-56,362-366 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (head) | depth 27 mm | 24 | 312-320,328-330,336-340,346-352,358-360,… |  |
| rat_prop | high | obj:bowl_1 | rat:chef | bowl_1 / chef (head) | depth 47 mm | 5 | 508,514-520 |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (upper_armL) | depth 18 mm | 64 | 6-12,30,36,44,48-50,56,70-72,82-84,88,98… |  |
| rat_float | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | gap 90 mm | 4 | 56,72,166,206 |  |
| rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 46 mm | 4 | 116,154,176,196 |  |
| held_vs_surface | high | obj:spider | prop:prop_kettle | dyn_spider_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 37 mm | 4 | 126,162-166 |  |
| rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (head) | depth 50 mm | 4 | 406,434,438,498 |  |
| rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (ear_01R) | depth 37 mm | 4 | 470,478-480,506 |  |
| rat_float | high | rat:plater | kitchen |  / kitchen_cabinets | gap 89 mm | 4 | 476,490-492,506 |  |
| poke:rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 46 mm | 4 | 175.5,195-196 |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (forearmR) | depth 25 mm | 29 | 16-18,24-26,32-34,40,86-88,106,144-146,1… |  |
| poke:held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 32 mm | 8 | 158.5,164.5-166.4,176.5,194-197 |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_counter | gap 73 mm | 3 | 28,44,254 |  |
| rat_prop | high | prop:prop_kettle | rat:peeler_2 | prop_kettle_merged_MAT_atlas_2 / peeler_2 (spine_01) | depth 50 mm | 3 | 68-72 |  |
| rat_float | high | rat:chopper | kitchen |  / kitchen_counter | gap 94 mm | 3 | 96,110-112 |  |
| held_vs_surface | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 48 mm | 3 | 254,546-548 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (tail_14) | depth 36 mm | 3 | 256,296-298 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (head) | depth 50 mm | 3 | 272,276,524 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (upper_armL) | depth 47 mm | 3 | 290,302,374 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (footR) | depth 34 mm | 3 | 356-360 |  |
| rat_prop | high | obj:bowl_3 | rat:cracker_2 | bowl_3 / cracker_2 (ear_01L) | depth 42 mm | 3 | 506-508,516 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (finger_1_02R) | depth 19 mm | 47 | 8-10,72,76,134,146-148,174-176,182,210,2… |  |
| rat_prop | high | obj:bowl_2 | rat:noodle_cook | bowl_2 / noodle_cook (tail_13) | depth 36 mm | 2 | 6,530 |  |
| rat_sunk | high | rat:cracker_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 2 | 26,132 |  |
| held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 38 mm | 2 | 26-28 |  |
| rat_float | high | rat:peeler_2 | kitchen |  / kitchen_cabinets | gap 47 mm | 2 | 70-72 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 42 mm | 2 | 88-90 |  |
| rat_float | high | rat:scorer | kitchen |  / kitchen_cabinets | gap 47 mm | 2 | 106,116 |  |
| held_vs_surface | high | kitchen | obj:tomato_3 | kitchen_counter / tom_peeled_flesh | depth 40 mm | 2 | 108,240 |  |
| rat_sunk | high | rat:peeler_1 | obj:ice_bath |  / prop_ice_bath_merged_ICE_cubes | depth 52 mm | 2 | 130,208 |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (upper_armL) | depth 48 mm | 2 | 260,534 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (head) | depth 47 mm | 2 | 272,508 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_1 | bowl_3 / peeler_1 (ear_01L) | depth 50 mm | 2 | 280,522 |  |
| held_vs_surface | high | obj:bowl_3 | obj:dish_greens | bowl_3 / dish_greens | depth 39 mm | 2 | 454,578 |  |
| poke:rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 34 mm | 2 | 194,197 |  |
| rat_sunk | high | rat:chopper | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 2 |  |
| rat_sunk | high | rat:scorer | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 6 |  |
| rat_prop | high | obj:bowl_3 | rat:noodle_cook | bowl_3 / noodle_cook (tail_11) | depth 39 mm | 1 | 6 |  |
| rat_float | high | rat:porter_b | prop:prop_cookbooks |  / prop_cookbooks_merged_MAT_atlas_2 | gap 52 mm | 1 | 18 |  |
| rat_sunk | high | rat:chopper | obj:tomato_3 |  / tom_scored_skin | depth 50 mm | 1 | 46 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 1 | 70 |  |
| rat_sunk | high | rat:peeler_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 162 |  |
| held_vs_surface | high | kitchen | obj:bowl_1 | kitchen_counter / bowl_1 | depth 42 mm | 1 | 256 |  |
| rat_sunk | high | rat:porter_b | prop:prop_dish_rack |  / prop_dish_rack_merged_MAT_atlas_2 | depth 48 mm | 1 | 272 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (forearmR) | depth 39 mm | 1 | 272 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_1 | bowl_2 / peeler_1 (finger_1_02L) | depth 46 mm | 1 | 280 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_2 | bowl_2 / peeler_2 (spine_01) | depth 39 mm | 1 | 282 |  |
| rat_sunk | high | rat:scorer | misc:letterboard |  | depth 57 mm | 1 | 290 |  |
| rat_prop | high | prop:prop_kettle | rat:porter_a | prop_kettle_merged_MAT_atlas_2 / porter_a (upper_armR) | depth 41 mm | 1 | 364 |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_cabinets | depth 51 mm | 1 | 368 |  |
| rat_float | high | rat:porter_b | obj:compost |  / compost_contents | gap 46 mm | 1 | 382 |  |
| rat_sunk | high | rat:porter_b | prop:prop_jars |  / prop_jars_merged_FOOD_atlas_5 | depth 60 mm | 1 | 392 |  |
| held_vs_surface | high | obj:bowl_3 | obj:colander | bowl_3 / prop_colander_merged_MAT_atlas_2 | depth 46 mm | 1 | 414 |  |
| rat_sunk | high | rat:plater | obj:plating_spider |  / dyn_spider_merged_MAT_atlas_2 | depth 59 mm | 1 | 422 |  |
| rat_sunk | high | rat:scallion_cut | obj:bowl_1 |  | depth 38 mm | 1 | 448 |  |
| rat_sunk | high | rat:plater | kitchen |  / kitchen_cabinets | depth 34 mm | 1 | 452 |  |
| held_vs_surface | high | obj:bowl_1 | obj:dish_greens | bowl_1 / dish_greens | depth 34 mm | 1 | 464 |  |
| rat_sunk | high | rat:plater | misc:posters |  | depth 39 mm | 1 | 478 |  |
| held_vs_surface | high | obj:bowl_1 | obj:bowl_3 | bowl_1 / bowl_3 | depth 43 mm | 1 | 522 |  |
| rat_sunk | high | rat:porter_b | obj:carton |  | depth 35 mm | 1 | 528 |  |
| rat_prop | high | obj:bowl_2 | rat:cracker_2 | bowl_2 / cracker_2 (finger_2_02L) | depth 36 mm | 1 | 528 |  |
| rat_sunk | high | rat:peeler_2 | kitchen |  / kitchen_counter | depth 46 mm | 1 | 542 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (head) | depth 34 mm | 1 | 548 |  |
| rat_sunk | high | rat:porter_a | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 554 |  |
| poke:rat_sunk | high | rat:peeler_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 162 |  |
| poke:rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 48 mm | 1 | 51 |  |
| poke:held_vs_surface | high | obj:pot | prop:prop_kettle | prop_pot_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 1 | 53.5 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (hips) | depth 32 mm | 6 | 354,448,456-458,464-466 |  |
| poke:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 9 | 50.4-53.5,157.5,167-169.5,198.5 |  |
| poke:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 5 | 167-169.5,194.4,198.5 |  |
| rat_sunk | high | rat:porter_a | obj:bowl_2 |  / fill | depth 33 mm | 1 | 508 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (toeL) | depth 31 mm | 6 | 98-100,112,136-138,178 |  |
| prop_prop | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 4 | 86-90,120 |  |
| held_vs_surface | high | kitchen | obj:knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 31 mm | 3 | 254-258 |  |
| prop_prop | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 2 | 128,158 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (upper_armL) | depth 19 mm | 41 | 8-10,72,100,128,134-136,148-150,156-158,… |  |
| rat_rat | high | rat:scallion_cut | rat:seasoner | scallion_cut / seasoner (thighL/hips) | depth 28 mm | 11 | 540,544-546,552-566 |  |
| rat_prop | high | prop:prop_kettle | rat:scorer | prop_kettle_merged_MAT_atlas_2 / scorer (thighL) | depth 31 mm | 2 | 92,116 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (hips) | depth 29 mm | 8 | 300-310,316,398 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (spine_01/head) | depth 26 mm | 17 | 300-306,316-320,382,388,392-394,400-410 |  |
| rat_prop | high | obj:carton | rat:cracker_1 | carton / cracker_1 (forearmR) | depth 15 mm | 52 | 82,296-298,324,412-504,536 |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (upper_armL) | depth 15 mm | 49 | 30,58-60,80-92,102-106,122-124,144-146,2… |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (tail_01) | depth 30 mm | 4 | 482-484,492,568 |  |
| needle:rat_prop | high | obj:oil_dish | rat:blancher | oil_dish / blancher (head) | depth 26 mm | 15 | 288-292,304-308,312-328 |  |
| rat_sunk | high | rat:peeler_2 | prop:prop_letterboard |  / prop_letterboard_merged_MAT_atlas_2 | depth 31 mm | 1 | 524 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (thighR) | depth 19 mm | 36 | 2-8,14-18,258-260,294-296,532,542,554-59… |  |
| held_vs_surface | high | kitchen | obj:wok_spoon | kitchen_counter / spoon | depth 29 mm | 5 | 400-406,412 |  |
| prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 300 | 0-598 |  |
| rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (head/hips) | depth 29 mm | 2 | 54,516 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 13 mm | 86 | 0-6,16-20,32,40-46,50,58,66,74-76,82-84,… |  |
| held_vs_surface | high | obj:plating_spider | obj:pot | spider_basket / prop_pot_merged_MAT_atlas_2 | depth 26 mm | 12 | 316-338 |  |
| poke:held_vs_surface | high | obj:spider | prop:prop_kettle | dyn_spider_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 28 mm | 4 | 161.4-162,164.5-166.4 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_a | stand_porter_a_merged_MAT_atlas_2 / porter_a (hips) | depth 28 mm | 4 | 254,404,418,444 |  |
| rat_prop | high | obj:plating_spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (spine_01) | depth 24 mm | 15 | 418,422,510-534 |  |
| prop_prop | high | obj:spider | prop:prop_kettle | spider_basket / prop_kettle_merged_MAT_atlas_2 | depth 28 mm | 2 | 120,158 |  |
| poke:prop_prop | high | obj:spider | prop:prop_kettle | spider_basket / prop_kettle_merged_MAT_atlas_2 | depth 28 mm | 2 | 157.5,198.5 |  |
| rat_sunk | high | rat:noodle_cook | prop:stand_porters_group |  / stand_porter_b_merged_MAT_atlas_2 | depth 28 mm | 1 | 22 |  |
| rat_sunk | high | rat:blancher | prop:prop_garlic |  / prop_garlic_merged_FOOD_atlas_6 | depth 28 mm | 1 | 572 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (ear_01L) | depth 28 mm | 2 | 248-250 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (finger_4_02L) | depth 26 mm | 7 | 276-278,530-538 |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 27 mm | 2 | 20-22 |  |
| rat_prop | high | prop:prop_jars | rat:noodle_cook | prop_jars_merged_FOOD_atlas / noodle_cook (tail_01) | depth 28 mm | 1 | 28 |  |
| held_vs_holder | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (upper_armR) | depth 28 mm | 1 | 576 |  |
| rat_prop | high | obj:plating_spider | rat:porter_a | spider_basket / porter_a (hips) | depth 25 mm | 9 | 294,372,510-522 |  |
| rat_rat | high | rat:peeler_1 | rat:taster | peeler_1 / taster (hips/tail_01) | depth 28 mm | 1 | 518 |  |
| rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (tail_02) | depth 17 mm | 31 | 294-350,526-528 |  |
| rat_float | high | rat:seasoner | kitchen |  / kitchen_counter | gap 27 mm | 1 | 388 |  |
| rat_sunk | high | rat:scallion_wash | obj:towel |  | depth 27 mm | 1 | 546 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (head/hips) | depth 25 mm | 8 | 36,42,48,68,94,98,120,124 |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 25 mm | 8 | 452-454,464-466,476-478,492-494 |  |
| rat_prop | high | obj:spider | rat:blancher | spider_basket / blancher (tail_01) | depth 26 mm | 3 | 88-90,170 |  |
| rat_prop | high | obj:dish_whites | rat:cracker_1 | dish_whites / cracker_1 (hips) | depth 27 mm | 2 | 356,362 |  |
| rat_prop | high | prop:stand_blancher | rat:noodle_cook | stand_blancher_body / noodle_cook (upper_armR) | depth 27 mm | 1 | 252 |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (spine_01) | depth 24 mm | 9 | 298-304,308,318,404-408 |  |
| rat_sunk | high | rat:blancher | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 27 mm | 1 | 24 |  |
| poke:held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 8 | 163.5-168.5,174-176.5 |  |
| rat_prop | high | prop:prop_dish_rack | rat:porter_b | prop_dish_rack_merged_MAT_atlas_2 / porter_b (hips) | depth 26 mm | 4 | 250-254,272 |  |
| prop_prop | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_MAT_atlas_2 | depth 10 mm | 292 | 0-136,154-598 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 24 mm | 8 | 152-154,158,188-190,196,230-232 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | depth 21 mm | 17 | 8-10,310-338 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (upper_armR) | depth 10 mm | 85 | 32-34,48-56,62-72,118-250,266-272,292 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (head) | depth 10 mm | 66 | 68-80,88-104,114-128,136-142,152-160,170… |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (ear_01L) | depth 25 mm | 5 | 350-356,362 |  |
| rat_rat | high | rat:porter_a | rat:scallion_cut | porter_a / scallion_cut (hips/thighL) | depth 26 mm | 1 | 576 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (ear_01L/spine_01) | depth 26 mm | 2 | 24,352 |  |
| rat_rat | high | rat:scallion_cut | rat:taster | scallion_cut / taster (thighR/hips) | depth 20 mm | 20 | 408-422,426-446,508 |  |
| rat_prop | high | prop:prop_jars | rat:blancher | prop_jars_merged_FOOD_atlas / blancher (upper_armR) | depth 26 mm | 1 | 4 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 6 | 142-144,150-152,156-158 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_a | cracker_1 / porter_a (head/spine_01) | depth 25 mm | 2 | 254,370 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (finger_4_02R) | depth 25 mm | 4 | 256-262 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (ear_01R) | depth 24 mm | 6 | 128,180-182,188,192-194 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 6 | 50.4-51,180.4-181,193.4-194 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 126-130,138-140 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 164-168,174-176 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 206-210,216-218 |  |
| held_vs_holder | high | obj:colander | rat:plater | colander_body / plater (hips) | depth 24 mm | 5 | 412-414,442-446 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_b | peeler_2 / porter_b (tail_08/hips) | depth 25 mm | 3 | 262,270,282 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_1 | cracker_1 / peeler_1 (hips/thighR) | depth 25 mm | 4 | 52,294,546-548 |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (hips/ear_01L) | depth 24 mm | 7 | 60-62,114,158,388,394-396 |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (ear_01L) | depth 25 mm | 2 | 296-298 |  |
| prop_prop | high | obj:oil_dish | obj:wok_eggs | oil_dish / scrambled_egg | depth 20 mm | 17 | 348-380 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (hips) | depth 25 mm | 2 | 50.4-51 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footR) | depth 9 mm | 60 | 12,62,172-174,182-184,192,206,214,224,23… |  |
| rat_prop | high | obj:egg_bowl | rat:porter_b | egg_bowl / porter_b (hips) | depth 25 mm | 1 | 352 |  |
| poke:held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 5 | 196-199.5 |  |
| held_vs_holder | high | obj:dish_whites | rat:taster | dish_whites / taster (ear_01L) | depth 25 mm | 1 | 360 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 12 | 0-2,280-298 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (hips) | depth 25 mm | 2 | 4,50 |  |
| rat_rat | high | rat:blancher | rat:peeler_1 | blancher / peeler_1 (head/hips) | depth 25 mm | 1 | 202 |  |
| poke:rat_float | high | rat:peeler_1 | kitchen |  / kitchen_counter | gap 25 mm | 1 | 166.4 |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (toeR) | depth 17 mm | 25 | 36-38,50-52,298-300,308,332,350,374,378-… |  |
| held_vs_holder | high | obj:oil_dish | rat:chef | oil_dish / chef (ear_01L) | depth 25 mm | 2 | 300,306 |  |
| poke:held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 4 | 158.5,161.4-163.5 |  |
| rat_rat | high | rat:porter_a | rat:taster | porter_a / taster (thighL/spine_01) | depth 25 mm | 2 | 368,508 |  |
| poke:held_vs_surface | high | obj:spider | obj:tomato_3 | spider_basket / tom_scored_skin | depth 25 mm | 2 | 156,164.5 |  |
| needle:prop_prop | high | obj:tomato_3 | prop:prop_board | tom_quartered_1_1 / prop_board_merged_MAT_atlas_2 | depth 15 mm | 31 | 270-330 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_peeled_flesh / peeler_1 (head) | depth 24 mm | 4 | 50.4,155.4-157.5 |  |
| prop_prop | high | obj:dish_greens | prop:prop_mug | dish_greens / prop_mug_merged_MAT_atlas_2 | depth 23 mm | 6 | 480-490 |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_01) | depth 24 mm | 4 | 300,384-388 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 3 | 196-200 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (upper_armL) | depth 24 mm | 3 | 414,450,492 |  |
| prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 280 | 0-294,308-328,348-380,392-598 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 16 mm | 26 | 50.4-51,53.5,155.4,157.5-158.5,161.4-162… |  |
| poke:prop_prop | high | obj:pot | obj:tomato_3 | prop_pot_merged_MAT_atlas_2 / tom_scored_skin | depth 23 mm | 5 | 174-175.5,195-196 |  |
| held_vs_holder | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (chest) | depth 24 mm | 4 | 530-536 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (head/spine_01) | depth 23 mm | 7 | 262,270,524-526,542-544,548 |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_counter / dyn_spider_merged_MAT_atlas_2 | depth 21 mm | 13 | 316-324,328-332,336,346-348,546-548 |  |
| rat_prop | high | obj:bowl_2 | rat:cracker_1 | bowl_2 / cracker_1 (tail_13) | depth 24 mm | 3 | 4,10,276 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 2 | 4-6 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 6-8 |  |
| held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 14-16 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (finger_1_02L) | depth 24 mm | 2 | 298-300 |  |
| poke:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| prop_prop | high | obj:tomato_2 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 24 mm | 3 | 126,158,162 |  |
| rat_prop | high | prop:prop_jars | rat:porter_b | prop_jars_merged_FOOD_atlas / porter_b (toeL) | depth 24 mm | 3 | 274,392-394 |  |
| poke:prop_prop | high | obj:tomato_2 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 24 mm | 3 | 157.5,161.4-162 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 160-162 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 238-240 |  |
| rat_prop | high | prop:prop_garlic | rat:blancher | prop_garlic_merged_FOOD_atlas_6 / blancher (hips) | depth 24 mm | 1 | 572 |  |
| poke:held_vs_surface | high | obj:tomato_1 | obj:tomato_2 | tom_scored_skin / tom_scored_skin | depth 24 mm | 2 | 52.5-53.5 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (ear_01L/spine_01) | depth 24 mm | 3 | 300,342,382 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (hips/thighR) | depth 24 mm | 2 | 386-388 |  |
| rat_rat | high | rat:chef | rat:chopper | chef / chopper (hips/upper_armL) | depth 20 mm | 12 | 332,340,364-368,372,380,408,424,444,492-… |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 300 | 0-598 |  |
| rat_prop | high | obj:tomato_3 | rat:chopper | tom_peeled_flesh / chopper (head) | depth 23 mm | 5 | 46,260-262,294,298 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 8 mm | 140 | 320-598 |  |
| rat_rat | high | rat:peeler_1 | rat:seasoner | peeler_1 / seasoner (hips/thighL) | depth 24 mm | 1 | 58 |  |
| rat_prop | high | obj:colander | rat:cracker_1 | colander_body / cracker_1 (hips) | depth 20 mm | 13 | 416-440 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (spine_01) | depth 21 mm | 9 | 330-340,346,382,390 |  |
| held_vs_holder | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (finger_4_02R) | depth 23 mm | 3 | 520-522,528 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 23 mm | 2 | 0-2 |  |
| rat_prop | high | obj:plating_spider | rat:scallion_cut | spider_basket / scallion_cut (chest) | depth 24 mm | 1 | 354 |  |
| poke:prop_prop | high | obj:tomato_3 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 24 mm | 1 | 198.5 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_whole_skin / tom_whole_skin | depth 22 mm | 7 | 0-2,288-296 |  |
| held_vs_surface | high | obj:tomato_1 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 24 mm | 1 | 54 |  |
| needle:prop_prop | high | obj:plating_spider | prop:prop_mug | spider_basket / prop_mug_merged_MAT_atlas_2 | depth 14 mm | 31 | 270-330 |  |
| rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (hips) | depth 23 mm | 2 | 24-26 |  |
| held_vs_surface | high | obj:tomato_2 | prop:stand_reader | tom_blanched_skin / stand_reader_merged_MAT_atlas_2 | depth 23 mm | 2 | 80,168 |  |
| rat_float | high | rat:blancher | prop:prop_fruit_bowl |  / prop_fruit_bowl_merged_MAT_atlas_2 | gap 23 mm | 1 | 8 |  |
| needle:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 31 | 270-330 |  |
| needle:rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (upper_armR/hips) | depth 22 mm | 4 | 282,286-290 |  |
| held_vs_surface | high | kitchen | obj:egg_1 | kitchen_counter / egg_whole | depth 23 mm | 3 | 36-40 |  |
| rat_rat | high | rat:chopper | rat:taster | chopper / taster (thighR/hips) | depth 23 mm | 3 | 84,106,526 |  |
| rat_prop | high | obj:salt | rat:porter_b | prop_salt_merged_FOOD_atlas_6 / porter_b (hips) | depth 23 mm | 1 | 368 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (finger_1_02L) | depth 22 mm | 5 | 524-530,544 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (spine_01) | depth 23 mm | 1 | 18 |  |
| rat_prop | high | obj:egg_bowl | rat:blancher | egg_bowl / blancher (hips) | depth 23 mm | 1 | 48 |  |
| rat_prop | high | obj:wok | rat:plater | prop_wok_merged_MAT_atlas_2 / plater (spine_01) | depth 22 mm | 3 | 470,476,490 |  |
| prop_prop | high | obj:plating_spider | prop:prop_mug | spider_basket / prop_mug_merged_MAT_atlas_2 | depth 14 mm | 29 | 258-314 |  |
| prop_prop | high | obj:pot | obj:tomato_2 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 23 mm | 1 | 154 |  |
| held_vs_surface | high | kitchen | obj:bowl_2 | kitchen_counter / bowl_2 | depth 23 mm | 1 | 276 |  |
| rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (spine_01/forearmR) | depth 22 mm | 3 | 390-392,398 |  |
| held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_counter / tom_blanched_skin | depth 23 mm | 2 | 168,178 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (spine_02/ear_01L) | depth 18 mm | 14 | 22,554-556,560,564,572-576,580-584,590,5… |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 15 mm | 25 | 322,414-416,422-424,430,436,442-444,450-… |  |
| held_vs_surface | high | kitchen | obj:egg_4 | kitchen_counter / egg_whole | depth 22 mm | 3 | 110,114-116 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (ear_01R) | depth 22 mm | 3 | 156-158.5 |  |
| held_vs_surface | high | kitchen | obj:egg_2 | kitchen_counter / egg_whole | depth 22 mm | 2 | 62-64 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeling_skin / peeler_2 (head) | depth 22 mm | 2 | 144,148 |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (forearmL) | depth 12 mm | 34 | 4,12,26,70,100,116-118,144,158-160,168-1… |  |
| rat_prop | high | obj:egg_1 | rat:peeler_1 | egg_cracked / peeler_1 (spine_01) | depth 23 mm | 1 | 52 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (hips) | depth 22 mm | 2 | 202,220 |  |
| poke:rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (spine_01/ear_01R) | depth 22 mm | 2 | 50.4,180.4 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (hips) | depth 20 mm | 9 | 392-406,538 |  |
| needle:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (tail_05) | depth 17 mm | 18 | 270,288-292,304-330 |  |
| held_vs_surface | high | kitchen | obj:egg_3 | kitchen_counter / egg_whole | depth 22 mm | 2 | 88-90 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (spine_02) | depth 22 mm | 3 | 138,150-152 |  |
| rat_prop | high | obj:plating_spider | rat:cracker_1 | dyn_spider_merged_MAT_atlas_2 / cracker_1 (spine_01) | depth 18 mm | 15 | 506-534 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 50 | 0,4,8,14,24,30,40,46-48,52,60-62,66,78,9… |  |
| rat_prop | high | obj:carton | rat:peeler_1 | carton / peeler_1 (hips) | depth 16 mm | 19 | 140-148,152-154,158,178,182-198,218 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_ICE_cubes / peeler_1 (spine_01) | depth 19 mm | 10 | 64,130-136,168,172,208,212-214 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_FOOD_atlas_16 / porter_b (tail_01) | depth 21 mm | 2 | 388-390 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged_MAT_atlas_2 / porter_a (hips) | depth 22 mm | 1 | 366 |  |
| rat_prop | high | kitchen | rat:chef | kitchen_counter / chef (forearmR) | depth 21 mm | 3 | 400-402,538 |  |
| rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (ear_01L) | depth 20 mm | 5 | 122,130-132,156,160 |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 113 | 0-24,396-398,404-598 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 4 | 80-84,96 |  |
| rat_rat | high | rat:noodle_cook | rat:plater | noodle_cook / plater (ear_01R/spine_01) | depth 21 mm | 3 | 0,418,424 |  |
| held_vs_surface | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 21 mm | 1 | 260 |  |
| rat_prop | high | obj:dish_whites | rat:blancher | dish_whites / blancher (shinR) | depth 21 mm | 1 | 30 |  |
| poke:prop_prop | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_MAT_atlas_2 | depth 10 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (spine_01) | depth 19 mm | 7 | 298-308,318 |  |
| rat_rat | high | rat:blancher | rat:scallion_cut | blancher / scallion_cut (hips/tail_07) | depth 21 mm | 1 | 26 |  |
| rat_float | high | rat:porter_b | prop:prop_dish_rack |  / prop_dish_rack_merged_MAT_atlas_2 | gap 21 mm | 1 | 254 |  |
| rat_rat | high | rat:cracker_2 | rat:scallion_wash | cracker_2 / scallion_wash (hips/upper_armL) | depth 21 mm | 1 | 516 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (upper_armL) | depth 10 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 3 | 30-32,46 |  |
| rat_sunk | high | rat:noodle_cook | obj:wok |  / prop_wok_merged_MAT_atlas_2 | depth 21 mm | 1 | 538 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 3 | 106-108,122 |  |
| rat_prop | high | prop:prop_dish_rack | rat:scallion_wash | prop_dish_rack_merged_MAT_atlas_2 / scallion_wash (spine_01) | depth 20 mm | 3 | 546-550 |  |
| rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (ear_01R/spine_02) | depth 19 mm | 6 | 34-38,80,86-88 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (footR) | depth 15 mm | 18 | 300,304-308,350,354-364,368-370,376-382,… |  |
| rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (hips) | depth 19 mm | 5 | 160,180-184,222 |  |
| held_vs_surface | high | kitchen | obj:tomato_1 | kitchen_counter / tom_blanched_skin | depth 20 mm | 2 | 4,132 |  |
| held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 2 | 56-58 |  |
| held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged_MAT_atlas_2 / spider_basket | depth 19 mm | 5 | 116,154,174,194-196 |  |
| poke:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (ear_01R) | depth 17 mm | 11 | 50.4-53.5,158.5,164.5,169.5,173.4,180.4-… |  |
| held_vs_holder | high | obj:plate_egg | rat:taster | plate_egg / taster (spine_02) | depth 21 mm | 1 | 388 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (tail_03) | depth 16 mm | 15 | 56,108,508-514,518-534 |  |
| prop_prop | high | obj:carton | obj:noodles | carton / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 17 mm | 11 | 416-436 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_1 | prop_garlic_merged_FOOD_atlas_6 / peeler_1 (hips) | depth 20 mm | 1 | 524 |  |
| rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (hips/ear_01L) | depth 20 mm | 1 | 576 |  |
| rat_rat | high | rat:blancher | rat:scorer | blancher / scorer (thighL/tail_14) | depth 20 mm | 3 | 86-90 |  |
| rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (spine_01/ear_01R) | depth 20 mm | 2 | 192,508 |  |
| rat_prop | high | obj:dish_whites | rat:plater | dish_whites / plater (forearmL) | depth 20 mm | 1 | 484 |  |
| rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (shinL) | depth 19 mm | 6 | 26,132,224,286,348,500 |  |
| rat_prop | high | obj:oil_dish | rat:seasoner | oil_dish / seasoner (shinR) | depth 20 mm | 2 | 394-396 |  |
| poke:rat_prop | high | obj:carton | rat:peeler_1 | carton / peeler_1 (hips) | depth 16 mm | 14 | 155.4,157.5,181-183.5,193.4-198.5 |  |
| rat_rat | high | rat:porter_a | rat:scallion_wash | porter_a / scallion_wash (spine_01/finger_2_02R) | depth 15 mm | 16 | 252,404-406,410,414,418-420,432,438-440,… |  |
| rat_prop | high | prop:prop_dish_rack | rat:noodle_cook | prop_dish_rack_merged_MAT_atlas_2 / noodle_cook (spine_01) | depth 20 mm | 2 | 6,12 |  |
| needle:prop_prop | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_MAT_atlas_2 | depth 10 mm | 31 | 270-330 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (upper_armR) | depth 14 mm | 19 | 298,304-306,314-332,336-338,346,356,362,… |  |
| prop_prop | high | obj:carton | obj:colander | carton / colander_body | depth 16 mm | 13 | 416-440 |  |
| prop_prop | high | obj:pot | obj:tomato_3 | prop_pot_merged_MAT_atlas_2 / tom_scored_skin | depth 20 mm | 2 | 174,196 |  |
| rat_rat | high | rat:scallion_cut | rat:scallion_wash | scallion_cut / scallion_wash (spine_01/ear_01L) | depth 19 mm | 4 | 54,58-60,64 |  |
| rat_sunk | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | depth 20 mm | 1 | 124 |  |
| rat_prop | high | prop:prop_mug | rat:porter_a | prop_mug_merged_MAT_atlas_2 / porter_a (hips) | depth 20 mm | 1 | 294 |  |
| rat_prop | high | obj:dish_greens | rat:porter_a | dish_greens / porter_a (shinR) | depth 20 mm | 2 | 390,506 |  |
| rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (spine_01/thighL) | depth 20 mm | 1 | 40 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 19 mm | 4 | 118-120,124,536 |  |
| rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (spine_01/head) | depth 19 mm | 4 | 142,506,550,554 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (forearmR) | depth 18 mm | 5 | 162,200,240,246,532 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (forearmR) | depth 19 mm | 4 | 2,6,12,16 |  |
| rat_prop | high | obj:scallions | rat:cracker_1 | scal_whole_leaves / cracker_1 (spine_01) | depth 20 mm | 1 | 24 |  |
| rat_sunk | high | rat:scallion_cut | kitchen |  / kitchen_counter | depth 20 mm | 1 | 578 |  |
| rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (upper_armL) | depth 7 mm | 40 | 50-52,68,126-128,132-136,144-146,152-164… |  |
| held_vs_surface | high | obj:spider | obj:tomato_3 | dyn_spider_merged_MAT_atlas_2 / tom_scored_skin | depth 20 mm | 1 | 126 |  |
| rat_prop | high | obj:tomato_1 | rat:blancher | tom_scored_skin / blancher (thighL) | depth 20 mm | 1 | 90 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (hips/head) | depth 19 mm | 4 | 10,36,288-290 |  |
| rat_prop | high | prop:prop_kettle | rat:peeler_1 | prop_kettle_merged_MAT_atlas_2 / peeler_1 (thighL) | depth 19 mm | 4 | 124,128,202,206 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (chest) | depth 19 mm | 3 | 36,72,296 |  |
| poke:rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_ICE_cubes / peeler_1 (spine_02) | depth 19 mm | 2 | 166.4-167 |  |
| rat_prop | high | obj:plating_spider | rat:seasoner | spider_basket / seasoner (head) | depth 19 mm | 1 | 402 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_whole_skin / prop_board_merged_MAT_atlas_2 | depth 19 mm | 3 | 6,162-164 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_2 | prop_ice_bath_merged_MAT_atlas_2 / tom_blanched_skin | depth 19 mm | 2 | 84,174 |  |
| poke:prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:tomato_2 | prop_ice_bath_merged_ICE_cubes / tom_blanched_skin | depth 18 mm | 4 | 166.4-167,173.4-174 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (forearmR) | depth 19 mm | 1 | 66 |  |
| rat_prop | high | obj:compost | rat:noodle_cook | compost_bowl / noodle_cook (spine_02) | depth 18 mm | 3 | 38,534-536 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:noodle_cook | prop_fruit_bowl_merged_FOOD_atlas_16 / noodle_cook (tail_01) | depth 19 mm | 2 | 32-34 |  |
| poke:held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 19 mm | 2 | 161.4-162 |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged_MAT_atlas_2 / porter_a (footR) | depth 18 mm | 4 | 296,384,552-554 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (spine_02) | depth 16 mm | 11 | 346-352,358-360,366,372-374,382-384 |  |
| held_vs_holder | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (thighL) | depth 19 mm | 1 | 364 |  |
| rat_rat | high | rat:chopper | rat:scallion_cut | chopper / scallion_cut (forearmR/hips) | depth 19 mm | 1 | 526 |  |
| rat_prop | high | obj:carton | rat:porter_a | carton / porter_a (tail_05) | depth 18 mm | 5 | 248,268,288,376,540 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_cracked / cracker_1 (forearmR) | depth 18 mm | 3 | 92-94,98 |  |
| poke:rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (forearmR) | depth 18 mm | 2 | 161.4-162 |  |
| prop_prop | high | obj:egg_3 | prop:prop_garlic | egg_whole / prop_garlic_merged_FOOD_atlas_6 | depth 19 mm | 1 | 534 |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (ear_01R) | depth 13 mm | 18 | 136-138,146,190,210-214,250,258,544-546,… |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged_MAT_atlas_2 / spider_basket | depth 17 mm | 6 | 174-175.5,194-196 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 18 mm | 4 | 186,192-194,202 |  |
| rat_prop | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (spine_02) | depth 18 mm | 2 | 136,142 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (tail_05) | depth 18 mm | 2 | 64,68 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 16 mm | 7 | 0-12 |  |
| needle:prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 31 | 270-330 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (finger_1_02R) | depth 17 mm | 5 | 298,384-390 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (tail_05) | depth 11 mm | 23 | 410,416-420,424-434,440,448-450,456,464-… |  |
| rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (spine_01/ear_01L) | depth 18 mm | 1 | 484 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 3 | 18-22 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (upper_armL) | depth 18 mm | 3 | 18-22 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 2 | 0-2 |  |
| rat_sunk | high | rat:porter_a | kitchen |  / kitchen_counter | depth 18 mm | 1 | 282 |  |
| rat_sunk | high | rat:porter_a | obj:plate_egg |  | depth 18 mm | 1 | 368 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 15 mm | 9 | 0-16 |  |
| poke:rat_prop | high | kitchen | rat:peeler_1 | kitchen_cabinets / peeler_1 (finger_4_02L) | depth 16 mm | 8 | 156-157.5,161.4,163.5,181,193.4-194,199.… |  |
| rat_prop | high | prop:stand_porters_group | rat:peeler_1 | stand_porter_a_merged_MAT_atlas_2 / peeler_1 (forearmR) | depth 17 mm | 3 | 534,538-540 |  |
| needle:rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (ear_01L/head) | depth 18 mm | 2 | 270,282 |  |
| needle:rat_sunk | high | rat:blancher | obj:oil_dish |  / fill | depth 17 mm | 5 | 294-302 |  |
| rat_prop | high | obj:scallions | rat:peeler_1 | scal_whole_leaves / peeler_1 (spine_02) | depth 18 mm | 1 | 22 |  |
| prop_prop | high | obj:egg_2 | prop:prop_garlic | egg_whole / prop_garlic_merged_FOOD_atlas_6 | depth 18 mm | 1 | 534 |  |
| rat_prop | high | obj:ice_bath | rat:plater | prop_ice_bath_merged_MAT_atlas_2 / plater (head) | depth 17 mm | 2 | 464-466 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_blanched_skin / peeler_2 (head) | depth 16 mm | 5 | 180.4,194-195.4 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 31 | 270-330 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (upper_armR) | depth 17 mm | 3 | 18-22 |  |
| poke:held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 17 mm | 3 | 182.5-183.5,193.4 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 15 mm | 9 | 0-16 |  |
| rat_prop | high | obj:dish_greens | rat:porter_b | dish_greens / porter_b (handL) | depth 17 mm | 1 | 540 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 15 mm | 9 | 0-16 |  |
| rat_prop | high | prop:prop_mug | rat:chopper | prop_mug_merged_MAT_atlas_2 / chopper (head) | depth 17 mm | 2 | 76,94 |  |
| rat_prop | high | obj:plate_egg | rat:scallion_cut | plate_egg / scallion_cut (spine_01) | depth 16 mm | 4 | 332,346,378,402 |  |
| poke:rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (thighL) | depth 16 mm | 4 | 180.4-183.5 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (thighR) | depth 16 mm | 6 | 10-12,20,284,288,296 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (finger_1_02R) | depth 13 mm | 15 | 50.4-52.5,156-158.5,164.5-167,181,193.4-… |  |
| rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (spine_02) | depth 15 mm | 8 | 98,116-118,136,154,174-176,196 |  |
| rat_prop | high | obj:towel | rat:noodle_cook | towel / noodle_cook (spine_01) | depth 17 mm | 1 | 6 |  |
| held_vs_surface | high | obj:scallions | prop:prop_board | scal_whole_leaves / prop_board_merged_MAT_atlas_2 | depth 17 mm | 1 | 22 |  |
| rat_prop | high | prop:prop_egg_carton | rat:porter_a | carton_lid / porter_a (ear_01R) | depth 17 mm | 1 | 16 |  |
| rat_prop | high | obj:recipe_card | rat:noodle_cook | recipe_card / noodle_cook (thighL) | depth 17 mm | 1 | 256 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_2 | bowl_3 / peeler_2 (spine_01) | depth 17 mm | 1 | 282 |  |
| rat_sunk | high | rat:chef | obj:bowl_1 |  | depth 17 mm | 1 | 514 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (shinL) | depth 16 mm | 4 | 22,36-38,574 |  |
| poke:rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (hips/tail_03) | depth 17 mm | 1 | 53.5 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_14) | depth 13 mm | 11 | 2-18,22-24 |  |
| poke:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 23 | 155.4-158.5,161.4,173.4-176.5,180.4-183.… |  |
| rat_prop | high | prop:stand_ladle | rat:porter_b | stand_ladle_body / porter_b (tail_14) | depth 17 mm | 1 | 4 |  |
| rat_sunk | high | rat:scallion_cut | obj:dish_greens |  / fill | depth 17 mm | 1 | 456 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 33 | 80-82,92-100,112-118,122-124,130-138,150… |  |
| needle:rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (thighR) | depth 12 mm | 15 | 290-292,306-330 |  |
| rat_prop | high | obj:skins_3 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (spine_01) | depth 16 mm | 1 | 544 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (head) | depth 15 mm | 6 | 44,98,296,320,386-388 |  |
| needle:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (tail_02) | depth 10 mm | 20 | 270,288-296,304-330 |  |
| rat_prop | high | obj:carton | rat:seasoner | carton / seasoner (forearmR) | depth 16 mm | 1 | 508 |  |
| needle:rat_rat | high | rat:peeler_2 | rat:porter_b | peeler_2 / porter_b (spine_01/head) | depth 16 mm | 1 | 270 |  |
| rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (shinR/thighR) | depth 16 mm | 2 | 46,538 |  |
| rat_prop | high | obj:egg_bowl | rat:scallion_cut | egg_bowl / scallion_cut (spine_02) | depth 16 mm | 2 | 342-344 |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (spine_01/upper_armL) | depth 16 mm | 2 | 380,536 |  |
| rat_prop | high | prop:prop_mug | rat:plater | prop_mug_merged_MAT_atlas_2 / plater (spine_02) | depth 16 mm | 1 | 492 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (finger_2_02L) | depth 16 mm | 3 | 48-50,548 |  |
| rat_rat | high | rat:cracker_2 | rat:scorer | cracker_2 / scorer (spine_02/ear_01L) | depth 16 mm | 2 | 506,536 |  |
| rat_prop | high | obj:plating_spider | rat:chef | spider_basket / chef (ear_01L) | depth 16 mm | 2 | 508,536 |  |
| rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (spine_02/finger_2_02L) | depth 16 mm | 1 | 68 |  |
| rat_prop | high | obj:colander | rat:scallion_wash | colander_body / scallion_wash (spine_01) | depth 16 mm | 1 | 446 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 15 mm | 4 | 146-148,152,156 |  |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (head) | depth 12 mm | 13 | 290,296,550-552,556-558,564,572,580,584,… |  |
| poke:rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (ear_01R) | depth 16 mm | 1 | 176.5 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 15 mm | 3 | 56,96,536 |  |
| rat_prop | high | obj:carton | rat:noodle_cook | carton / noodle_cook (tail_03) | depth 16 mm | 2 | 344-346 |  |
| rat_rat | high | rat:chef | rat:plater | chef / plater (thighL/head) | depth 16 mm | 2 | 476,484 |  |
| prop_prop | high | obj:egg_1 | prop:prop_garlic | egg_whole / prop_garlic_merged_FOOD_atlas_6 | depth 16 mm | 1 | 534 |  |
| needle:rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (hips/thighR) | depth 15 mm | 4 | 288,314-318 |  |
| rat_rat | high | rat:chopper | rat:peeler_2 | chopper / peeler_2 (spine_01/ear_01L) | depth 15 mm | 2 | 256-258 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 15 mm | 4 | 254-260 |  |
| rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 16 mm | 1 | 310 |  |
| rat_prop | high | obj:spider | rat:peeler_1 | spider_basket / peeler_1 (thighL) | depth 15 mm | 3 | 70-72,202 |  |
| rat_rat | high | rat:seasoner | rat:taster | seasoner / taster (thighR/tail_03) | depth 15 mm | 2 | 388,506 |  |
| prop_prop | high | obj:pot | obj:tomato_1 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 15 mm | 1 | 116 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (thighL) | depth 15 mm | 1 | 222 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 15 mm | 3 | 342,360-362 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_a | prop_garlic_merged_FOOD_atlas_6 / porter_a (shinL) | depth 15 mm | 3 | 536,548-550 |  |
| rat_prop | high | obj:wok | rat:noodle_cook | prop_wok_merged_MAT_atlas_2 / noodle_cook (spine_01) | depth 15 mm | 2 | 340,538 |  |
| rat_prop | high | prop:prop_mug | rat:blancher | prop_mug_merged_MAT_atlas_2 / blancher (thighR) | depth 15 mm | 2 | 568-570 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:blancher | tasting_spoon / blancher (thighL) | depth 15 mm | 1 | 50.4 |  |
| poke:rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (shoulderR) | depth 14 mm | 6 | 155.4,174-175.5,195-196 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (chest) | depth 15 mm | 2 | 412-414 |  |
| rat_prop | high | obj:egg_2 | rat:peeler_2 | egg_whole / peeler_2 (hips) | depth 15 mm | 1 | 58 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 15 mm | 2 | 120,124 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_peeled_flesh / scorer (spine_02) | depth 14 mm | 3 | 90,160,284 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_board | tom_quartered_1_1 / prop_board_merged_MAT_atlas_2 | depth 15 mm | 1 | 270 |  |
| held_vs_surface | high | obj:egg_1 | obj:egg_bowl | egg_cracked / egg_bowl | depth 15 mm | 1 | 46 |  |
| held_vs_surface | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 15 mm | 1 | 298 |  |
| rat_prop | high | prop:prop_board | rat:porter_b | prop_board_merged_MAT_atlas_2 / porter_b (tail_02) | depth 14 mm | 2 | 262,282 |  |
| rat_prop | high | obj:bowl_2 | rat:seasoner | bowl_2 / seasoner (thighR) | depth 15 mm | 1 | 506 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (spine_02) | depth 13 mm | 7 | 532-534,538-546 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (spine_02) | depth 15 mm | 1 | 552 |  |
| poke:rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (shinR) | depth 13 mm | 5 | 157.5-158.5,194.4-196 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_b_merged_MAT_atlas_2 / porter_b (forearmL) | depth 8 mm | 19 | 26,32,66,106,248,404-406,418,424-426,432… |  |
| rat_prop | high | prop:prop_oil | rat:scorer | prop_oil_merged_MAT_atlas_2 / scorer (spine_01) | depth 14 mm | 1 | 108 |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (finger_3_02R) | depth 12 mm | 9 | 50.4-53.5,168.5,174,180.4,197-198.5 |  |
| rat_prop | high | obj:brush | rat:scorer | brush / scorer (thighR) | depth 14 mm | 2 | 26-28 |  |
| needle:prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 31 | 270-330 |  |
| poke:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (tail_04) | depth 9 mm | 15 | 50.4-51,156,162-168.5,173.4,176.5,180.4,… |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_1 | recipe_card / tom_scored_skin | depth 14 mm | 1 | 60 |  |
| rat_prop | high | obj:skins_2 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (spine_01) | depth 14 mm | 1 | 544 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (neck) | depth 14 mm | 2 | 310,316 |  |
| rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_b_merged_MAT_atlas_2 / noodle_cook (upper_armR) | depth 14 mm | 1 | 22 |  |
| rat_prop | high | obj:dish_whites | rat:chef | dish_whites / chef (tail_05) | depth 14 mm | 1 | 384 |  |
| held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged_MAT_atlas_2 / prop_board_merged_MAT_atlas_2 | depth 13 mm | 5 | 24-26,258-260,284 |  |
| rat_prop | high | prop:stand_chef | rat:seasoner | stand_chef_merged_MAT_atlas_2 / seasoner (thighL) | depth 14 mm | 1 | 388 |  |
| prop_prop | high | obj:egg_3 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_MAT_atlas_ds | depth 11 mm | 9 | 0-16 |  |
| prop_prop | high | kitchen | obj:wok_eggs | kitchen_counter / scrambled_egg | depth 8 mm | 17 | 348-380 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 5 | 534-542 |  |
| rat_sunk | high | rat:peeler_1 | obj:salt |  / prop_salt_merged_MAT_atlas_2 | depth 14 mm | 1 | 64 |  |
| poke:held_vs_surface | high | obj:tomato_1 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 14 mm | 1 | 53.5 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 13 mm | 3 | 186,190-192 |  |
| poke:rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (forearmL) | depth 13 mm | 2 | 193.4-194.4 |  |
| held_vs_surface | high | obj:dish_whites | obj:tasting_spoon | dish_whites / tasting_spoon | depth 14 mm | 1 | 356 |  |
| poke:rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (toeR) | depth 8 mm | 19 | 50.4-52.5,156,158.5,161.4-162,164.5-168.… |  |
| rat_rat | high | rat:blancher | rat:seasoner | blancher / seasoner (thighR/head) | depth 13 mm | 1 | 384 |  |
| poke:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (finger_4_02R) | depth 11 mm | 7 | 51,167-168.5,173.4-174,180.4,182.5 |  |
| rat_rat | high | rat:peeler_1 | rat:scorer | peeler_1 / scorer (hips/head) | depth 13 mm | 3 | 50,226,248 |  |
| held_vs_surface | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_quartered_0_2 | depth 13 mm | 2 | 276-278 |  |
| poke:rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (shinR) | depth 13 mm | 2 | 50.4-51 |  |
| rat_prop | high | obj:scallions | rat:scallion_wash | scal_whole_leaves / scallion_wash (spine_01) | depth 13 mm | 1 | 28 |  |
| held_vs_holder | high | obj:compost | rat:porter_a | compost_bowl / porter_a (head) | depth 12 mm | 6 | 526-536 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (spine_01/finger_4_02L) | depth 13 mm | 1 | 64 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_3 | recipe_card / tom_scored_skin | depth 13 mm | 1 | 102 |  |
| held_vs_surface | high | kitchen | obj:pot | kitchen_counter / prop_pot_merged_MAT_atlas_2 | depth 13 mm | 3 | 52,364,368 |  |
| rat_prop | high | obj:wok_spoon | rat:porter_a | spoon / porter_a (thighR) | depth 13 mm | 2 | 266,542 |  |
| held_vs_surface | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 1 | 274 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (shinL) | depth 13 mm | 2 | 456,470 |  |
| prop_prop | high | obj:egg_2 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_MAT_atlas_ds | depth 10 mm | 9 | 0-16 |  |
| rat_prop | high | prop:prop_scallion_board | rat:scallion_cut | scallion_board / scallion_cut (finger_1_02R) | depth 6 mm | 23 | 4,10,106,130,136-138,152,158-160,198-200… |  |
| rat_prop | high | obj:carton | rat:blancher | carton / blancher (thighR) | depth 13 mm | 1 | 44 |  |
| rat_prop | high | obj:noodles | rat:cracker_1 | dyn_noodles_cooked_merged_FOOD_atlas_18 / cracker_1 (tail_01) | depth 10 mm | 10 | 416-426,430-436 |  |
| held_vs_holder | high | obj:bowl_3 | rat:blancher | bowl_3 / blancher (forearmL) | depth 13 mm | 1 | 576 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_peeling_skin / peeler_2 (finger_4_02L) | depth 12 mm | 2 | 226,236 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:chopper | prop_scallion_dishes_merged_MAT_atlas_2 / chopper (thighL) | depth 13 mm | 1 | 536 |  |
| prop_prop | high | obj:pot | obj:sponge | prop_pot_merged_MAT_atlas_2 / dyn_sponge_merged_MAT_atlas_2 | depth 8 mm | 13 | 0-24 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:plater | stand_noodle_cook_body / plater (head) | depth 12 mm | 2 | 500,506 |  |
| held_vs_surface | high | obj:tomato_1 | prop:stand_reader | tom_scored_skin / stand_reader_merged_MAT_atlas_2 | depth 12 mm | 1 | 60 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:peeler_1 | prop_scallion_dishes_merged_MAT_atlas_2 / peeler_1 (tail_01) | depth 12 mm | 1 | 528 |  |
| rat_sunk | high | rat:noodle_cook | obj:compost |  / compost_contents | depth 12 mm | 1 | 38 |  |
| rat_prop | high | obj:brush | rat:porter_a | brush / porter_a (thighR) | depth 12 mm | 1 | 384 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_cracked / cracker_1 (thighR) | depth 12 mm | 2 | 42,52 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (handR) | depth 12 mm | 2 | 258-260 |  |
| rat_sunk | high | rat:chopper | obj:sugar_jar |  / sugar_contents | depth 12 mm | 1 | 86 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (hips) | depth 11 mm | 3 | 276-280 |  |
| poke:held_vs_surface | high | obj:carton | obj:tomato_2 | carton / tom_blanched_skin | depth 12 mm | 1 | 176.5 |  |
| rat_prop | high | obj:dish_greens | rat:blancher | dish_greens / blancher (tail_05) | depth 12 mm | 1 | 32 |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_2 | bowl_1 / peeler_2 (spine_01) | depth 12 mm | 1 | 262 |  |
| rat_rat | high | rat:cracker_1 | rat:plater | cracker_1 / plater (head/forearmR) | depth 12 mm | 1 | 416 |  |
| rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (shoulderR) | depth 11 mm | 3 | 66-68,536 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 11 mm | 3 | 192,224-226 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (forearmL) | depth 11 mm | 3 | 274-278 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 11 mm | 2 | 24-26 |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (shinL/tail_14) | depth 12 mm | 1 | 394 |  |
| poke:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 18 | 155.4-156,158.5,161.4-163.5,173.4-176.5,… |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 2 | 262-264 |  |
| needle:rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (tail_14) | depth 9 mm | 8 | 270-272,276-286 |  |
| rat_prop | high | obj:wok | rat:taster | prop_wok_merged_MAT_atlas_2 / taster (tail_01) | depth 11 mm | 2 | 356,362 |  |
| needle:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (footR) | depth 8 mm | 11 | 290,294-300,306-308,318-320,326-328 |  |
| held_vs_surface | high | obj:oil_dish | prop:stand_chef | oil_dish / stand_chef_merged_MAT_atlas_2 | depth 11 mm | 1 | 298 |  |
| rat_prop | high | obj:skins_1 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_25 / scorer (hips) | depth 11 mm | 1 | 544 |  |
| rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (spine_01) | depth 11 mm | 2 | 44,374 |  |
| prop_prop | high | obj:egg_4 | prop:prop_garlic | egg_whole / prop_garlic_merged_FOOD_atlas_6 | depth 11 mm | 1 | 534 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 9 mm | 7 | 50.4,176.5,193.4-196.4 |  |
| rat_prop | high | obj:pot | rat:chopper | prop_pot_merged_MAT_atlas_2 / chopper (head) | depth 11 mm | 1 | 40 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (thighR) | depth 11 mm | 1 | 56 |  |
| rat_rat | high | rat:scallion_wash | rat:seasoner | scallion_wash / seasoner (hips/tail_03) | depth 11 mm | 1 | 518 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (footL/spine_01) | depth 11 mm | 2 | 410,446 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (head) | depth 10 mm | 4 | 32-34,268,290 |  |
| held_vs_holder | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (head) | depth 10 mm | 3 | 306-310 |  |
| rat_prop | high | prop:prop_dish_rack | rat:porter_a | prop_dish_rack_merged_MAT_atlas_2 / porter_a (shoulderR) | depth 11 mm | 1 | 272 |  |
| poke:rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (forearmL) | depth 10 mm | 5 | 174,195-197 |  |
| rat_rat | high | rat:peeler_2 | rat:scallion_cut | peeler_2 / scallion_cut (shinL/tail_05) | depth 11 mm | 1 | 348 |  |
| rat_prop | high | prop:prop_candle | rat:porter_b | candle_wax / porter_b (spine_01) | depth 11 mm | 1 | 376 |  |
| held_vs_holder | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 11 mm | 1 | 412 |  |
| needle:rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (finger_4_02R/spine_01) | depth 9 mm | 6 | 272-278,282,286 |  |
| rat_prop | high | prop:prop_kettle | rat:noodle_cook | prop_kettle_merged_MAT_atlas_2 / noodle_cook (tail_08) | depth 11 mm | 1 | 2 |  |
| poke:rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_01) | depth 11 mm | 1 | 50.4 |  |
| rat_prop | high | prop:prop_bowls | rat:porter_a | prop_bowls_merged_MAT_atlas_2 / porter_a (shinL) | depth 11 mm | 1 | 18 |  |
| rat_prop | high | obj:egg_bowl | rat:chopper | egg_bowl / chopper (toeL) | depth 11 mm | 1 | 300 |  |
| rat_prop | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (head) | depth 10 mm | 2 | 50-52 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_1 | egg_cracked / cracker_1 (forearmL) | depth 10 mm | 2 | 122-124 |  |
| rat_rat | high | rat:chopper | rat:cracker_1 | chopper / cracker_1 (head/footL) | depth 10 mm | 1 | 300 |  |
| held_vs_surface | high | obj:noodles | obj:pot | noodles / prop_pot_merged_MAT_atlas_2 | depth 10 mm | 1 | 310 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_1 | prop_ice_bath_merged_MAT_atlas_2 / tom_blanched_skin | depth 10 mm | 1 | 132 |  |
| held_vs_surface | high | obj:colander | prop:stand_porters_group | colander_body / stand_porter_a_merged_MAT_atlas_2 | depth 10 mm | 1 | 446 |  |
| rat_prop | high | obj:ice_bath | rat:scorer | prop_ice_bath_merged_MAT_atlas_2 / scorer (hips) | depth 10 mm | 2 | 84,106 |  |
| rat_prop | high | obj:egg_bowl | rat:seasoner | egg_bowl / seasoner (head) | depth 10 mm | 1 | 148 |  |
| poke:rat_prop | high | obj:wok | rat:blancher | prop_wok_merged_MAT_atlas_2 / blancher (chest) | depth 10 mm | 1 | 53.5 |  |
| held_vs_surface | high | obj:compost | prop:prop_garlic | compost_bowl / prop_garlic_merged_FOOD_atlas_6 | depth 9 mm | 3 | 532-534,544 |  |
| held_vs_surface | high | obj:tomato_3 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 10 mm | 1 | 240 |  |
| obj_no_support | high | obj:egg_1 |  |  |  | 31 | 538-598 |  |
| obj_no_support | high | obj:egg_2 |  |  |  | 31 | 538-598 |  |
| obj_no_support | high | obj:egg_3 |  |  |  | 31 | 538-598 |  |
| obj_no_support | high | obj:egg_4 |  |  |  | 31 | 538-598 |  |
| needle:rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (head/head) | depth 9 mm | 4 | 296-302 |  |
| poke:rat_prop | high | obj:salt | rat:noodle_cook | prop_salt_merged_MAT_atlas_2 / noodle_cook (shinL) | depth 10 mm | 1 | 51 |  |
| rat_prop | high | misc:letterboard | rat:porter_a | ? / porter_a (tail_01) | depth 10 mm | 1 | 524 |  |
| prop_prop | high | obj:egg_1 | obj:ladle | egg_whole / dyn_ladle_merged_MAT_atlas_2 | depth 10 mm | 1 | 18 |  |
| rat_prop | high | misc:letterboard | rat:peeler_2 | ? / peeler_2 (ear_01L) | depth 10 mm | 1 | 524 |  |
| rat_prop | high | obj:bowl_3 | rat:blancher | bowl_3 / blancher (head) | depth 10 mm | 1 | 568 |  |
| held_vs_surface | high | obj:bowl_2 | obj:colander | bowl_2 / prop_colander_merged_MAT_atlas_2 | depth 10 mm | 1 | 442 |  |
| rat_prop | high | misc:posters | rat:plater | ? / plater (forearmL) | depth 9 mm | 2 | 478-480 |  |
| rat_prop | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (shoulderR) | depth 8 mm | 5 | 350,358-360,394,406 |  |
| rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (head) | depth 9 mm | 1 | 64 |  |
| poke:rat_rat | high | rat:cracker_2 | rat:peeler_2 | cracker_2 / peeler_2 (tail_10/shinR) | depth 9 mm | 1 | 52.5 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_cut | stand_porter_a_merged_MAT_atlas_2 / scallion_cut (toeL) | depth 9 mm | 1 | 26 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_2 | prop_ice_bath_merged_MAT_atlas_2 / peeler_2 (thighL) | depth 9 mm | 1 | 64 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (thighR/head) | depth 9 mm | 1 | 122 |  |
| rat_prop | high | obj:towel | rat:porter_b | towel / porter_b (toeR) | depth 9 mm | 1 | 250 |  |
| rat_prop | high | prop:stand_reader | rat:scallion_cut | stand_reader_merged_MAT_atlas_2 / scallion_cut (tail_02) | depth 9 mm | 1 | 468 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 9 mm | 2 | 224-226 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (ear_01L) | depth 9 mm | 2 | 300-302 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (forearmL) | depth 9 mm | 2 | 156,158.5 |  |
| rat_prop | high | obj:tomato_2 | rat:cracker_2 | tom_scored_skin / cracker_2 (tail_01) | depth 9 mm | 1 | 52 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (thighR) | depth 9 mm | 1 | 157.5 |  |
| rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (toeR) | depth 8 mm | 3 | 8,12-14 |  |
| rat_rat | high | rat:cracker_1 | rat:scorer | cracker_1 / scorer (head/hips) | depth 9 mm | 1 | 170 |  |
| rat_prop | high | obj:noodles | rat:cracker_2 | noodles / cracker_2 (tail_08) | depth 9 mm | 1 | 300 |  |
| poke:rat_prop | high | obj:brush | rat:peeler_2 | brush / peeler_2 (thighR) | depth 9 mm | 1 | 166.4 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 15 | 268-296 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 8 mm | 3 | 354,358,440 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_3 | prop_ice_bath_merged_MAT_atlas_2 / tom_blanched_skin | depth 8 mm | 2 | 208-210 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 6 mm | 8 | 272-274,288-298 |  |
| rat_prop | high | misc:letterboard | rat:noodle_cook | ? / noodle_cook (tail_01) | depth 8 mm | 2 | 42-44 |  |
| held_vs_surface | high | kitchen | obj:bowl_3 | kitchen_cabinets / bowl_3 | depth 9 mm | 1 | 574 |  |
| held_vs_surface | high | obj:carton | obj:ladle | carton / dyn_ladle_merged_MAT_atlas_2 | depth 9 mm | 1 | 18 |  |
| rat_prop | high | obj:ice_bath | rat:chopper | prop_ice_bath_merged_MAT_atlas_2 / chopper (spine_02) | depth 9 mm | 1 | 106 |  |
| held_vs_holder | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (finger_1_02L) | depth 9 mm | 1 | 294 |  |
| held_vs_surface | high | obj:dish_whites | obj:plating_spider | dish_whites / spider_basket | depth 9 mm | 1 | 354 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (head) | depth 7 mm | 7 | 392-400,404-406 |  |
| rat_prop | high | obj:towel | rat:scallion_wash | towel / scallion_wash (shinR) | depth 9 mm | 1 | 546 |  |
| poke:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footR) | depth 6 mm | 8 | 51,174,180.4-183.5,196.4,198.5 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01L) | depth 8 mm | 2 | 46-48 |  |
| rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_02) | depth 8 mm | 1 | 50 |  |
| rat_prop | high | prop:prop_crock | rat:porter_b | prop_crock_merged_MAT_atlas_2 / porter_b (chest) | depth 8 mm | 1 | 384 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 3 | 18-22 |  |
| rat_prop | high | prop:prop_crock | rat:noodle_cook | prop_crock_merged_MAT_atlas_2 / noodle_cook (shinL) | depth 8 mm | 1 | 36 |  |
| held_vs_surface | high | obj:bowl_1 | obj:noodles | bowl_1 / noodles | depth 8 mm | 1 | 302 |  |
| rat_prop | high | obj:egg_4 | rat:porter_a | egg_whole / porter_a (finger_4_02L) | depth 8 mm | 1 | 22 |  |
| rat_prop | high | misc:letterboard | rat:porter_b | ? / porter_b (thighR) | depth 8 mm | 1 | 378 |  |
| held_vs_surface | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 1 | 390 |  |
| held_vs_surface | high | obj:bowl_1 | obj:colander | bowl_1 / prop_colander_merged_MAT_atlas_2 | depth 8 mm | 1 | 442 |  |
| rat_prop | high | prop:prop_oil | rat:peeler_1 | prop_oil_merged_MAT_atlas_2 / peeler_1 (shinR) | depth 8 mm | 1 | 166 |  |
| held_vs_surface | high | obj:skins_2 | obj:tomato_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / tom_peeled_flesh | depth 8 mm | 1 | 192 |  |
| held_vs_surface | high | kitchen | obj:dish_whites | kitchen_counter / dish_whites | depth 8 mm | 1 | 356 |  |
| rat_prop | high | prop:prop_wine | rat:porter_b | prop_wine_merged_MAT_atlas_2 / porter_b (spine_01) | depth 8 mm | 1 | 386 |  |
| rat_prop | high | prop:prop_mug | rat:peeler_1 | prop_mug_merged_MAT_atlas_2 / peeler_1 (spine_02) | depth 7 mm | 2 | 74,522 |  |
| poke:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (tail_01) | depth 5 mm | 8 | 53.5,157.5-158.5,164.5,167-168.5,180.4,1… |  |
| rat_rat | high | rat:scorer | rat:seasoner | scorer / seasoner (shoulderL/hips) | depth 8 mm | 1 | 100 |  |
| rat_prop | high | obj:wok_spoon | rat:chopper | spoon / chopper (spine_01) | depth 8 mm | 1 | 408 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (ear_01R) | depth 8 mm | 1 | 372 |  |
| held_vs_surface | high | obj:pot | obj:sponge | prop_pot_merged_MAT_atlas_2 / dyn_sponge_merged_MAT_atlas_2 | depth 7 mm | 2 | 400-402 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 7 mm | 2 | 224-226 |  |
| poke:held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 2 | 155.4-156 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 7 | 316,320-324,328-330,334 |  |
| held_vs_holder | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (spine_02) | depth 7 mm | 1 | 364 |  |
| held_vs_surface | high | misc:posters | obj:ladle | ? / dyn_ladle_merged_MAT_atlas_2 | depth 7 mm | 1 | 482 |  |
| poke:rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (shoulderL) | depth 7 mm | 2 | 194.4-195 |  |
| prop_prop | high | obj:egg_2 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 5 | 66-68,72-76 |  |
| prop_prop | high | obj:egg_3 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 5 | 92-94,98-102 |  |
| held_vs_surface | high | obj:compost | prop:prop_board | compost_bowl / prop_board_merged_MAT_atlas_2 | depth 7 mm | 2 | 526-528 |  |
| held_vs_surface | high | obj:carton | obj:skins_1 | carton / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 7 mm | 1 | 150 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (shoulderL) | depth 6 mm | 3 | 58-60,124 |  |
| held_vs_surface | high | obj:egg_4 | obj:egg_bowl | egg_cracked / egg_bowl | depth 7 mm | 1 | 122 |  |
| rat_prop | high | obj:spider | rat:porter_b | spider_basket / porter_b (tail_14) | depth 7 mm | 1 | 366 |  |
| rat_prop | high | obj:knife | rat:porter_a | dyn_knife_merged_MAT_atlas_2 / porter_a (upper_armL) | depth 7 mm | 1 | 552 |  |
| held_vs_surface | high | obj:egg_bowl | prop:stand_chef | egg_bowl / stand_chef_merged_MAT_atlas_2 | depth 6 mm | 5 | 300-308 |  |
| held_vs_surface | high | obj:dish_greens | obj:dish_whites | dish_greens / dish_whites | depth 7 mm | 1 | 350 |  |
| rat_prop | high | obj:plating_spider | rat:noodle_cook | dyn_spider_merged_MAT_atlas_2 / noodle_cook (head) | depth 6 mm | 4 | 350,420-422,504 |  |
| prop_prop | high | obj:egg_1 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 3 | 42,48-50 |  |
| rat_prop | high | obj:scallions | rat:scallion_cut | scal_whole_band / scallion_cut (spine_02) | depth 7 mm | 1 | 40 |  |
| rat_rat | high | rat:blancher | rat:taster | blancher / taster (head/spine_02) | depth 7 mm | 1 | 50 |  |
| prop_prop | high | obj:egg_4 | obj:egg_bowl | egg_cracked / egg_bowl | depth 5 mm | 5 | 118-120,124-128 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:blancher | prop_fruit_bowl_merged_FOOD_atlas_16 / blancher (footL) | depth 7 mm | 1 | 8 |  |
| rat_prop | high | obj:egg_4 | rat:chopper | egg_cracked / chopper (tail_08) | depth 7 mm | 1 | 290 |  |
| prop_prop | high | obj:colander | obj:noodle_clump_1 | colander_body / dyn_noodles_cooked_merged_FOOD_atlas_13 | depth 7 mm | 1 | 420 |  |
| rat_prop | high | prop:stand_chef | rat:chef | stand_chef_merged_MAT_atlas_2 / chef (shinR) | depth 6 mm | 1 | 390 |  |
| rat_prop | high | obj:compost | rat:porter_a | compost_bowl / porter_a (ear_01L) | depth 6 mm | 1 | 524 |  |
| poke:held_vs_surface | high | obj:tomato_2 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 6 mm | 1 | 198.5 |  |
| rat_prop | high | obj:egg_3 | rat:porter_a | egg_whole / porter_a (finger_4_02R) | depth 6 mm | 1 | 22 |  |
| rat_prop | high | prop:prop_letterboard | rat:scorer | prop_letterboard_merged_MAT_atlas_2 / scorer (ear_01L) | depth 6 mm | 1 | 290 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (tail_01) | depth 6 mm | 1 | 340 |  |
| rat_prop | high | obj:pot | rat:scallion_wash | prop_pot_merged_MAT_atlas_2 / scallion_wash (head) | depth 6 mm | 1 | 550 |  |
| rat_prop | high | obj:egg_3 | rat:blancher | egg_whole / blancher (thighR) | depth 6 mm | 1 | 44 |  |
| rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged_MAT_atlas_2 / seasoner (ear_01L) | depth 6 mm | 1 | 138 |  |
| rat_prop | high | prop:prop_letterboard | rat:peeler_2 | prop_letterboard_merged_MAT_atlas_2 / peeler_2 (footL) | depth 6 mm | 1 | 524 |  |
| needle:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footL) | depth 6 mm | 1 | 284 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 3 | 224-228 |  |
| held_vs_holder | high | obj:plating_spider | rat:noodle_cook | dyn_spider_merged_MAT_atlas_2 / noodle_cook (head) | depth 5 mm | 3 | 254,346-348 |  |
| poke:prop_prop | high | obj:egg_1 | obj:egg_bowl | egg_whole / egg_bowl | depth 6 mm | 2 | 50.4-51 |  |
| held_vs_surface | high | obj:egg_3 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 1 | 96 |  |
| rat_prop | high | obj:salt | rat:peeler_1 | prop_salt_merged_MAT_atlas_2 / peeler_1 (shoulderR) | depth 6 mm | 1 | 166 |  |
| poke:rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (forearmL) | depth 6 mm | 1 | 169.5 |  |
| held_vs_surface | high | obj:bowl_3 | obj:plating_spider | bowl_3 / dyn_spider_merged_MAT_atlas_2 | depth 6 mm | 1 | 294 |  |
| rat_prop | high | prop:prop_serving_plate | rat:taster | prop_serving_plate_merged_MAT_atlas_2 / taster (tail_10) | depth 5 mm | 2 | 302-304 |  |
| rat_prop | high | prop:prop_letterboard | rat:porter_b | prop_letterboard_merged_MAT_atlas_2 / porter_b (thighR) | depth 6 mm | 1 | 378 |  |
| held_vs_surface | high | obj:plating_spider | obj:spider | spider_basket / spider_basket | depth 5 mm | 4 | 116,142-144,182 |  |
| rat_prop | high | obj:colander | rat:plater | colander_body / plater (ear_01L) | depth 5 mm | 2 | 416,440 |  |
| rat_prop | high | obj:bowl_2 | rat:taster | bowl_2 / taster (ear_01L) | depth 5 mm | 2 | 506-508 |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (tail_13) | depth 6 mm | 1 | 310 |  |
| prop_prop | high | obj:noodles | prop:prop_kettle | dyn_noodles_cooked_merged_FOOD_atlas_13 / kettle_lid | depth 6 mm | 1 | 364 |  |
| poke:held_vs_surface | high | obj:tomato_2 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 6 mm | 1 | 164.5 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 6 mm | 1 | 200 |  |
| rat_prop | high | obj:egg_bowl | rat:noodle_cook | egg_bowl / noodle_cook (head) | depth 6 mm | 1 | 340 |  |
| held_vs_surface | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 2 | 392,400 |  |
| held_vs_surface | high | obj:egg_bowl | obj:wok | egg_bowl / prop_wok_merged_MAT_atlas_2 | depth 5 mm | 1 | 314 |  |
| rat_prop | high | obj:tomato_2 | rat:scorer | tom_quartered_0_2 / scorer (forearmR) | depth 5 mm | 1 | 278 |  |
| held_vs_holder | high | obj:plating_spider | rat:porter_b | dyn_spider_merged_MAT_atlas_2 / porter_b (head) | depth 5 mm | 1 | 546 |  |
| poke:rat_rat | high | rat:blancher | rat:plater | blancher / plater (forearmR/tail_07) | depth 5 mm | 1 | 176.5 |  |
| needle:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 5 mm | 1 | 270 |  |
| held_vs_surface | high | obj:plate_egg | prop:stand_chef | plate_egg / stand_chef_merged_MAT_atlas_2 | depth 5 mm | 2 | 340,390 |  |
| rat_rat | high | rat:blancher | rat:chef | blancher / chef (tail_14/shinL) | depth 5 mm | 1 | 52 |  |
| rat_prop | high | obj:dish_whites | rat:chopper | dish_whites / chopper (tail_08) | depth 5 mm | 1 | 400 |  |
| rat_prop | high | prop:stand_chef | rat:porter_a | stand_chef_merged_MAT_atlas_2 / porter_a (tail_01) | depth 5 mm | 2 | 368-370 |  |
| held_vs_surface | high | obj:egg_bowl | obj:plate_egg | egg_bowl / plate_egg | depth 5 mm | 1 | 318 |  |
| rat_prop | high | obj:wok_eggs | rat:scallion_cut | scrambled_egg / scallion_cut (thighL) | depth 5 mm | 1 | 346 |  |
| poke:prop_prop | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_blanched_skin | depth 5 mm | 1 | 157.5 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:scallion_wash | prop_scallion_dishes_merged_MAT_atlas_2 / scallion_wash (footR) | depth 4 mm | 3 | 60,64-66 |  |
| rat_prop | high | obj:oil_dish | rat:porter_b | oil_dish / porter_b (tail_05) | depth 5 mm | 1 | 352 |  |
| prop_prop | high | obj:noodle_clump_1 | obj:noodles | dyn_noodles_cooked_merged_FOOD_atlas_18 / dyn_noodles_cooked_merged_FOOD_atlas_13 | depth 5 mm | 1 | 420 |  |
| held_vs_surface | high | obj:colander | obj:plating_spider | colander_body / spider_basket | depth 5 mm | 1 | 420 |  |
| rat_prop | high | prop:prop_letterboard | rat:porter_a | prop_letterboard_merged_MAT_atlas_2 / porter_a (footR) | depth 5 mm | 1 | 524 |  |
| rat_rat | high | rat:blancher | rat:plater | blancher / plater (tail_05/thighL) | depth 5 mm | 1 | 192 |  |
| poke:held_vs_surface | high | kitchen | obj:skins_2 | kitchen_counter / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 1 | 194.4 |  |
| rat_prop | high | obj:recipe_card | rat:blancher | recipe_card / blancher (chest) | depth 5 mm | 1 | 20 |  |
| rat_prop | high | prop:prop_mug | rat:porter_b | prop_mug_merged_MAT_atlas_2 / porter_b (thighR) | depth 5 mm | 1 | 290 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_MAT_atlas_2 / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 1 | 50.4 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_2 | egg_whole / cracker_2 (finger_4_02L) | depth 5 mm | 1 | 536 |  |
| rat_prop | high | obj:carton | rat:scallion_cut | carton / scallion_cut (tail_11) | depth 5 mm | 1 | 570 |  |
| prop_prop | high | obj:noodles | prop:prop_dish_rack | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_dish_rack_merged_MAT_atlas_2 | depth 4 mm | 2 | 396-398 |  |
| rat_prop | high | obj:dish_greens | rat:plater | dish_greens / plater (toeR) | depth 4 mm | 1 | 408 |  |
| held_vs_surface | high | kitchen | obj:scallion_knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 4 mm | 1 | 60 |  |
| rat_prop | high | obj:sponge | rat:porter_a | dyn_sponge_merged_MAT_atlas_2 / porter_a (tail_05) | depth 4 mm | 1 | 252 |  |
| rat_prop | high | obj:plating_spider | rat:porter_b | dyn_spider_merged_MAT_atlas_2 / porter_b (shinR) | depth 4 mm | 1 | 294 |  |
| rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (spine_01) | depth 4 mm | 1 | 386 |  |
| rat_prop | high | obj:carton | rat:scallion_wash | carton / scallion_wash (tail_11) | depth 4 mm | 1 | 518 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_MAT_atlas_2 / prop_pot_merged_MAT_atlas_2 | depth 4 mm | 1 | 370 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_2 | recipe_card / tom_scored_skin | depth 4 mm | 1 | 80 |  |
| held_vs_holder | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (forearmL) | depth 4 mm | 1 | 294 |  |
| poke:rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (tail_13) | depth 4 mm | 1 | 155.4 |  |
| rat_prop | high | obj:noodles | rat:scallion_cut | noodles / scallion_cut (tail_11) | depth 4 mm | 1 | 8 |  |
| no_support | high | rat:porter_a |  |  |  | 4 | 2-4,256,276 |  |
| no_support | high | rat:porter_b |  |  |  | 2 | 4,534 |  |
| no_support | high | rat:noodle_cook |  |  |  | 1 | 60 |  |
| no_support | high | rat:peeler_1 |  |  |  | 1 | 66 |  |
| rat_stacked | high | rat:scorer | rat:blancher |  | dist 0.034 m | 1 | 88 |  |
| no_support | high | rat:scorer |  |  |  | 1 | 108 |  |
| no_support | high | rat:blancher |  |  |  | 1 | 112 |  |
| rat_stacked | high | rat:taster | rat:cracker_1 |  | dist 0.0309 m | 1 | 318 |  |
| no_support | high | rat:scallion_wash |  |  |  | 1 | 528 |  |
| static_prop_prop | high | kitchen | prop:prop_shelf_dressing | kitchen_cabinets / prop_shelf_dressing_merged_FOOD_atlas_ds_8 | depth 18 mm | 3 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_basil | kitchen_wall / prop_basil_merged_FOOD_atlas_ds_8 | depth 12 mm | 2 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_rainwear | kitchen_wall / prop_rainwear_merged_MAT_atlas_2 | depth 12 mm | 1 | 0 |  |
| prop_prop | verify | kitchen | obj:egg_1 | compost_bin_lid / egg_whole | depth 13 mm | 31 | 538-598 |  |
| prop_prop | verify | kitchen | obj:egg_2 | compost_bin_lid / egg_whole | depth 13 mm | 31 | 538-598 |  |
| prop_prop | verify | kitchen | obj:egg_3 | compost_bin_lid / egg_whole | depth 13 mm | 31 | 538-598 |  |
| prop_prop | verify | kitchen | obj:egg_4 | compost_bin_lid / egg_whole | depth 13 mm | 31 | 538-598 |  |
| rat_overlap | high | rat:blancher | rat:chopper |  | dist 0.0307 m | 1 | 40 |  |
| rat_overlap | high | rat:taster | rat:chopper |  | dist 0.0345 m | 1 | 84 |  |
| rat_overlap | high | rat:porter_a | rat:porter_b |  | dist 0.036 m | 1 | 354 |  |
| rat_overlap | high | rat:chef | rat:chopper |  | dist 0.0312 m | 1 | 408 |  |
| rat_overlap | high | rat:taster | rat:cracker_1 |  | dist 0.0369 m | 1 | 408 |  |
| rat_overlap | high | rat:peeler_2 | rat:porter_a |  | dist 0.0264 m | 1 | 524 |  |
| poke:audit_stale_skin | high | rat:cracker_1 |  |  | dist 1.4223 m | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:audit_stale_skin | high | rat:scallion_wash |  |  | dist 1.6023 m | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:audit_stale_skin | high | rat:scallion_cut |  |  | dist 1.2772 m | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:audit_stale_skin | high | rat:porter_b |  |  | dist 0.0439 m | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| needle:audit_stale_skin | high | rat:cracker_1 |  |  | dist 1.4223 m | 31 | 270-330 |  |
| needle:audit_stale_skin | high | rat:scallion_wash |  |  | dist 1.5721 m | 31 | 270-330 |  |
| needle:audit_stale_skin | high | rat:scallion_cut |  |  | dist 1.2772 m | 31 | 270-330 |  |
| zfight_hint | high | kitchen | prop:prop_cookbooks | kitchen_room / prop_cookbooks_merged_MAT_atlas_2 |  | 1 | undefined |  |

## Allowlisted
- prop_prop obj:tomato_2 / obj:tomato_3: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (149)
- prop_prop obj:egg_2 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (217)
- prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (204)
- prop_prop obj:egg_2 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- prop_prop obj:tomato_1 / obj:tomato_2: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (149)
- prop_prop obj:tomato_1 / obj:tomato_3: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (149)
- rat_prop obj:bowl_3 / rat:scallion_cut: director: authored station pose, reared over the work (2026-12-14, 54e3f8b); window-scoped: scallion_cut sprinkling greens into bowl_3 (1)
- prop_prop obj:egg_3 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- rat_rat rat:chef / rat:taster: director: authored station pose, reared over the work (2026-12-14, 54e3f8b); window-scoped: chef x taster stir/fold crew pair on the crate (9)
- prop_prop obj:egg_1 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- prop_prop obj:egg_2 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- prop_prop obj:egg_1 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- needle:prop_prop obj:egg_2 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_3 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- needle:prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- poke:prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- poke:prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- needle:prop_prop obj:egg_2 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- prop_prop obj:egg_1 / obj:egg_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (230)
- prop_prop obj:egg_2 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (217)
- prop_prop obj:egg_3 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (204)
- needle:prop_prop obj:egg_3 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_3 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- needle:prop_prop obj:egg_1 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_2 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_4 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- needle:prop_prop obj:egg_1 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_1 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (204)
- prop_prop obj:skins_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (185)
- needle:prop_prop obj:egg_3 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_4 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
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
