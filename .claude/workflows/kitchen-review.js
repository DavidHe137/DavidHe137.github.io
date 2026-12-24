export const meta = {
  name: 'kitchen-review',
  description: 'Fresh-eyes review of the kitchen: reviewers look at pictures of the whole round, a judge with a camera of its own refutes or confirms each report',
  phases: [{ title: 'Look' }, { title: 'Judge' }],
}
// First: node tools/stage.mjs up; node tools/stage.mjs moments <dir> --every 12
// args: { dir, moments: ["t003.jpg", ...], ports: [8810, 8811] (a judge each: two on one page spoil each other's pictures), reviewers: 6, root: "/path/of/the/repository" }
const { dir, moments, ports, port = [].concat(ports || args.port || 8810), reviewers = 6, judges = port.length, root = '.' } = args
const DEFECTS = {
  type: 'object', required: ['defects'], properties: { defects: { type: 'array', items: {
    type: 'object', required: ['t', 'kind', 'what', 'where', 'severity', 'sure'],
    properties: {
      t: { type: 'number', description: 'second of the round (in the label of the picture)' },
      kind: { enum: ['clipping', 'floating', 'crowding', 'pose', 'scale_or_logic', 'missing_or_broken', 'other'] },
      what: { type: 'string', description: 'one plain sentence: which things, what is wrong' },
      where: { type: 'string', description: 'which of the six views, and the place in it' },
      severity: { enum: ['obvious', 'noticeable', 'nitpick'] },
      sure: { type: 'number', description: '0..1' } } } } } }
const CONTEXT = `A web page shows a 3D kitchen at night where 16 small low-poly rats cook noodles with tomato and egg on a counter (a round of about 6 minutes, then the picture goes dark and it starts again). Faceted low-poly fur is the intended style; the blurry far background is intended.`
const groups = Array.from({ length: reviewers }, (_, i) => moments.filter((_, j) => j % reviewers === i)).filter((g) => g.length)
const found = await parallel(groups.map((g, i) => () => agent(
  `${CONTEXT}\n\nYou are a picky visitor who has never seen it. Open EVERY picture below with the Read tool, one at a time, and look hard at each rat and each object for physical mistakes: things passing through each other, things in the air with nothing holding or supporting them, paws that do not reach what they hold, rats stacked or squeezed together, objects far too big for whoever carries them, things resting at impossible angles, objects half inside a surface, rats that pretend to work on nothing. Each picture shows ONE instant in six views (as the visitor sees it, then the left, the middle and the right part of the counter, then the left and the right half straight from above, where you can see whether two things that seem to touch are really beside each other): use the other views to confirm, and report a defect once. Do not report style, blur or lighting. Do not read any code. An empty list is a fine answer.\n\n${g.map((f) => `${dir}/${f}`).join('\n')}`,
  { label: `look ${i + 1}`, phase: 'Look', schema: DEFECTS, effort: 'medium' })))
const all = found.filter(Boolean).flatMap((r) => r.defects)
log(`${all.length} reports from ${found.filter(Boolean).length} of ${groups.length} reviewers`)
if (!all.length) return { defects: [], reports: 0 }
const JUDGED = { type: 'object', required: ['defects', 'patterns'], properties: {
  defects: { type: 'array', items: { type: 'object', required: ['t', 'what', 'kind', 'severity', 'real', 'why'], properties: { t: { type: 'number' }, what: { type: 'string' }, kind: { type: 'string' }, severity: { enum: ['obvious', 'noticeable', 'nitpick'] }, real: { type: 'boolean' }, why: { type: 'string', description: 'what you saw from which second side, or what the check said' } } } },
  patterns: { type: 'array', items: { type: 'string' }, description: 'root causes that explain several defects, most important first' } } }
all.sort((a, b) => a.t - b.t)
const parts = Array.from({ length: judges }, (_, i) => all.slice(Math.floor(i * all.length / judges), Math.floor((i + 1) * all.length / judges))).filter((p) => p.length)
const judged = await parallel(parts.map((p, i) => () => agent(
  `${CONTEXT}\n\nReviewers reported the defects below from pictures (${dir}/tNNN.jpg). Decide for each whether it is REAL. Do not decide from the same picture: take your own, close up and from at least one other side, of that second. In ${root}: STAGE_PORT=${port[i % port.length]} node tools/stage.mjs shot <out.jpg in your scratch folder> --t <s> --pos x,y,z --at x,y,z --fov 28 (x to the right, y up, z towards the visitor; the counter is x -2..1.05, z -0.64..0, top y 0.92, the hob to the right of it; node tools/stage.mjs without arguments lists ready-made cameras for --cam). STAGE_PORT=${port[i % port.length]} node tools/stage.mjs check <t0> <t1> --step 0.5 measures the meshes against each other in that stretch. Use only that port (the other judge has its own page), one command at a time; only shot and check, no reload, no plan. Try to refute each report (a shadow, perspective, a thing in front of another, an actual support); merge duplicates; then name the patterns behind the real ones. Change no files in the repository.\n\n${JSON.stringify(p)}`,
  { label: `judge ${i + 1}`, phase: 'Judge', schema: JUDGED })))
const J = judged.filter(Boolean)
if (J.length < parts.length) log(`${parts.length - J.length} of ${parts.length} judges gave no answer: their reports are unverified`)
return { reports: all.length, defects: J.flatMap((j) => j.defects), patterns: J.flatMap((j) => j.patterns) }
