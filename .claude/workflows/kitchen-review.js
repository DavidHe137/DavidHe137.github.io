export const meta = {
  name: 'kitchen-review',
  description: 'Fresh-eyes review of rendered kitchen frames: reviewers look, one judge merges and refutes',
  phases: [{ title: 'Look' }, { title: 'Judge' }],
}
// args: { dir, frames: [["name.jpg", ...] per moment], reviewers: 8 }
const { dir, moments, reviewers = 8 } = args
const DEFECTS = {
  type: 'object', required: ['defects'], properties: { defects: { type: 'array', items: {
    type: 'object', required: ['frame', 'kind', 'what', 'where', 'severity', 'sure'],
    properties: {
      frame: { type: 'string' },
      kind: { enum: ['clipping', 'floating', 'crowding', 'pose', 'scale_or_logic', 'missing_or_broken', 'other'] },
      what: { type: 'string', description: 'one plain sentence: which things, what is wrong' },
      where: { type: 'string', description: 'place in the picture, e.g. "centre, by the mug"' },
      severity: { enum: ['obvious', 'noticeable', 'nitpick'] },
      sure: { type: 'number', description: '0..1' } } } } } }
const CONTEXT = `A web page shows a 3D kitchen at night where 16 small low-poly rats cook noodles with tomato and egg on a counter (12-minute loop). Faceted low-poly fur is the intended style; blurry far background is intended.`
const groups = Array.from({ length: reviewers }, (_, i) => moments.filter((_, j) => j % reviewers === i)).filter(g => g.length)
const found = await parallel(groups.map((g, i) => () => agent(
  `${CONTEXT}\n\nYou are a picky visitor who has never seen it. Open EVERY picture below with the Read tool, one at a time, and look hard at each rat and each object for physical mistakes: things passing through each other, things in the air with nothing holding or supporting them, paws that do not reach what they hold, rats stacked or squeezed together, objects far too big for whoever carries them, things resting at impossible angles, objects half inside a surface.\nPictures with the same tNNN prefix show the same instant from different cameras: use them to confirm (report a defect once, under the frame that shows it best).\nDo not guess: if a close view shows it is fine, leave it out. Do not report picture quality, lighting or style.\n\nPictures (folder ${dir}):\n${g.flat().join('\n')}`,
  { label: `look ${i + 1}`, phase: 'Look', schema: DEFECTS, effort: 'medium' })))
const all = found.filter(Boolean).flatMap(r => r.defects)
log(`${all.length} reports from ${found.filter(Boolean).length} of ${groups.length} reviewers`)
if (!all.length) return { defects: [], reports: 0 }
const JUDGED = { type: 'object', required: ['defects', 'patterns'], properties: {
  defects: { type: 'array', items: { type: 'object', required: ['frame', 'what', 'kind', 'severity', 'real', 'why'], properties: { frame: { type: 'string' }, what: { type: 'string' }, kind: { type: 'string' }, severity: { enum: ['obvious', 'noticeable', 'nitpick'] }, real: { type: 'boolean' }, why: { type: 'string' } } } },
  patterns: { type: 'array', items: { type: 'string' }, description: 'root causes that explain several defects, most important first' } } }
const judged = await agent(`${CONTEXT}\n\nReviewers reported the defects below from pictures in ${dir}. Open the picture for each report (Read tool) and decide whether it is REAL: try to refute it (a shadow, perspective, a thing in front of another, an actual support). Merge duplicates. Then name the patterns behind them.\n\n${JSON.stringify(all)}`, { label: 'judge', phase: 'Judge', schema: JUDGED })
return { reports: all.length, ...judged }
