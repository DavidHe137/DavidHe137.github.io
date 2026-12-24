export const meta = {
  name: 'kitchen-stations',
  description: 'Station owners each fix a list of faults in their own part of the kitchen stage script, side by side, until the mesh check is clean and the pictures read well',
  phases: [{ title: 'Stations', detail: 'one agent per station file, each in its own working copy with its own page' }],
}
// First, once per station, from the repository: git worktree add <dir>/<id> -b st/<id>  (tools/node_modules is not in git: link it there)
// args: { dir: "/abs/worktrees", stations: [{ id: "eggs", port: 8821, faults: ["109 s: ...", ...], notes?: "..." }], only what has something to do }
// Afterwards: merge the st/ branches (each touches its own file), node tools/stage_ways.mjs, node tools/check_stage.mjs, then the kitchen-review workflow.
const { dir, stations } = args
const OWN = {
  eggs: { rats: 'cracker_1, cracker_2, seasoner', places: 'p_cracker_1, p_cracker_2, p_seasoner, salt_home, carton_home', story: 'crack the last eggs into the bowl beside the crate, whisk, salt; later salt the pan, tidy up, watch' },
  tomatoes: { rats: 'peeler_1 and peeler_2 (until they leave for the table), chopper, scorer', places: 'p_peeler_1, p_peeler_2, p_chopper, p_scorer, tomato_board, cut, compost_home', story: 'peel, quarter, hand the wedges into the bowl for the cooks; clean up' },
  wok: { rats: 'chef, taster', places: 'p_chef, p_taster, ladle_home, egg_bowl_home', story: 'on the crate before the wok: pour, stir, fold, taste, ladle sauce into the three bowls' },
  noodles: { rats: 'noodle_cook, blancher, plater', places: 'p_noodle_cook, p_blancher, p_plater, burner_pot, colander_home', story: 'cook noodles in the pot; the plater lifts portions into each bowl that is pushed under it' },
  scallions: { rats: 'scallion_cut, scallion_wash, peeler_1 as garnisher', places: 'p_scallion_cut, p_scallion_wash and the places in its file', story: 'slice scallions at the small board on the left, carry the greens to the table, garnish' },
  table: { rats: 'porter_a, porter_b, peeler_2 as porter, and all who eat at the end', places: 'p_porter_a, p_porter_b, fill, lane_e, t1..t3, b1_home..b3_home and the places in its file', story: 'push the bowls from filling to saucing and back to the table; the meal' },
}
const prompt = (s) => { const o = OWN[s.id], W = `${dir}/${s.id}`; return `You own ONE station of a three.js kitchen scene in which sixteen low-poly rats cook tomato-and-egg noodles together. It is written as a script that an engine compiles without ever pushing anything out of the way; your job is to get your station to the point where it is simply correct (nothing clips, floats, hovers near paws or jumps; no rat does senseless things) and nice to watch.

WORK ONLY IN ${W} (a git worktree on branch st/${s.id}). Always cd there first; use absolute paths. Never touch other copies of the repository. Never push. Commit in your worktree as you go (short messages, no model names, no attribution lines).

READ FIRST: docs/contracts/stage.md (the script language, units, clips, tools), then content/scene/stage.json and content/scene/stage/${s.id}.json. If something in the language is unclear, src/characters/stage.js is the compiler (VERBS section).

YOUR PAGE: export STAGE_PORT=${s.port}; node tools/stage.mjs up (1 to 4 minutes: in the background). Then plan / check / shot / map / does. Foreground commands are cut off at 120 s. The machine is shared: check only the stretches you need (--step 1 for a first look, 0.5 to confirm). When done: node tools/stage.mjs down.

YOU MAY EDIT content/scene/stage/${s.id}.json, and in content/scene/stage.json only ${o.places}. Anything else (engine in src/, tools/, other stations) is not yours: first look for a way within your file, otherwise report it as a request with evidence. Cues that other stations wait for keep their names and meaning, and their times within about 5 s.

YOUR RATS: ${o.rats}. THE STORY: ${o.story}.

FAULTS TO FIX (seconds of the round; found by the mesh check or by reviewers looking at pictures):
${s.faults.map((f) => '- ' + f).join('\n')}
${s.notes ? `\nNOTES: ${s.notes}\n` : ''}
DONE MEANS, in this order: (1) plan reports no problem from your station; (2) check of every stretch you changed, --step 0.5, has no fault with your rats or things (do not hide faults: no allow-list edits, no making things invisible); (3) you have looked at pictures of every action you changed from at least two sides, close enough to see paws (--pos/--at/--fov 25..34): paws hold what they should, nothing floats, sinks or passes through anything, the rat looks at what it does, one can tell what it is doing; (4) things come from somewhere and go somewhere, and nothing changes state without a rat doing it. When two are too close, move the place or change the order of steps rather than nudging by millimetres. Prefer few actions that are certainly right over many that are doubtful. Leave what already works as it is.

FINAL ANSWER: structured report. Be exact and honest about what is left; the integrator merges your branch and re-checks everything.` }
const REPORT = { type: 'object', required: ['station', 'summary', 'fixed', 'faults_left', 'requests', 'cue_changes'], properties: {
  station: { type: 'string' }, summary: { type: 'string' }, fixed: { type: 'array', items: { type: 'string' } },
  faults_left: { type: 'array', items: { type: 'object', required: ['fault', 'why'], properties: { fault: { type: 'string' }, why: { type: 'string' } } } },
  requests: { type: 'array', description: 'changes needed outside your files', items: { type: 'object', required: ['what', 'evidence'], properties: { what: { type: 'string' }, evidence: { type: 'string' }, where: { type: 'string' } } } },
  cue_changes: { type: 'string' } } }
const R = await parallel(stations.map((s) => () => agent(prompt(s), { label: s.id, phase: 'Stations', schema: REPORT })))
R.forEach((r, i) => { if (!r) log(`${stations[i].id}: no report; look at its branch before merging`) })
return R
