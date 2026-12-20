// Drops auto-resolved touch-ups that a later check blames for NEW issues.
//
// Usage: node tools/prune_touchups.mjs --report <check_report.json> --baseline <check_report.json>
//          [--touchups content/scene/touchups.json] [--pad 1] [--dry 1]
//
// A resolver entry (note "resolve_cycle: ...") is verified against the schedule and bake of its run; a later
// re-plan or re-bake can turn it into a collision of its own. Every visible episode of --report that is not in
// --baseline (same kind, pair and start within ~10 s, as tools/check_cycle.mjs matches them) takes out the
// resolver entries on the same rat or object whose window overlaps the episode's (padded by --pad s).
// Hand-made entries are never touched. Re-check after pruning, then re-run tools/resolve_cycle.mjs.
import fs from "node:fs";
import path from "node:path";

const opt = { touchups: "content/scene/touchups.json", pad: 1, dry: 0 };
const a = process.argv.slice(2);
for (let i = 0; i < a.length; i += 2) { const k = a[i].replace(/^--/, ""); opt[k] = isNaN(Number(a[i + 1])) ? a[i + 1] : Number(a[i + 1]); }
if (!opt.report || !opt.baseline) { console.error("need --report and --baseline"); process.exit(2); }
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const rd = (p) => JSON.parse(fs.readFileSync(path.resolve(root, p), "utf8"));
const rep = rd(opt.report), base = rd(opt.baseline);
const sig = (e) => `${e.kind}|${e.a}|${e.b}|${Math.round(e.t0 / 10)}`;
const had = new Set(base.visible.map(sig));
const fresh = rep.visible.filter((e) => !e.allowed && !had.has(sig(e)));
const tuPath = path.resolve(root, opt.touchups);
const doc = JSON.parse(fs.readFileSync(tuPath, "utf8"));
const list = Array.isArray(doc) ? doc : doc.entries;
const who = (e) => [e.a, e.b].filter((x) => /^(rat|obj):/.test(x)).map((x) => x.split(":")[1]);
const drop = new Set();
for (const e of fresh) {
	const ids = who(e);
	list.forEach((u, i) => {
		if (!/^resolve_cycle/.test(u.note || "")) return;
		if (!ids.includes(u.rat ?? u.obj)) return;
		if (u.t1 < e.t0 - opt.pad || u.t0 > e.t1 + opt.pad) return;
		drop.add(i);
	});
}
console.log(`${fresh.length} new episodes; ${drop.size} resolver entries to drop (of ${list.filter((u) => /^resolve_cycle/.test(u.note || "")).length})`);
for (const i of [...drop].sort((x, y) => x - y)) console.log(`  - ${list[i].rat ?? list[i].obj} t ${list[i].t0}-${list[i].t1}: ${list[i].note}`);
if (!opt.dry && drop.size) {
	const kept = list.filter((_, i) => !drop.has(i));
	if (Array.isArray(doc)) doc.splice(0, doc.length, ...kept); else doc.entries = kept;
	fs.writeFileSync(tuPath, JSON.stringify(doc, null, 1) + "\n");
}
