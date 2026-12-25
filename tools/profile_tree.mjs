import fs from "node:fs"; const [f, min = 40, depth = 14] = process.argv.slice(2); const p = JSON.parse(fs.readFileSync(f)); const N = new Map(p.nodes.map((n) => [n.id, { ...n, self: 0 }])); p.samples.forEach((id, i) => (N.get(id).self += p.timeDeltas[i] / 1000));
// merge children by name
const nm = (n) => `${n.callFrame.functionName || "(anon)"} ${n.callFrame.url.split("/").pop()}:${n.callFrame.lineNumber + 1}`;
const tot = (ns) => ns.reduce((s, n) => s + n.self + tot((n.children || []).map((c) => N.get(c))), 0);
const show = (ns, d) => { const g = new Map(); for (const n of ns) { const k = nm(n); (g.get(k) || g.set(k, []).get(k)).push(n); } [...g].map(([k, l]) => [k, l, tot(l)]).filter((x) => x[2] >= min).sort((a, b) => b[2] - a[2]).forEach(([k, l, t]) => { console.log("  ".repeat(d) + t.toFixed(0) + " " + k); if (d < depth) show(l.flatMap((n) => (n.children || []).map((c) => N.get(c))), d + 1); }); };
show([p.nodes[0]].map((n) => N.get(n.id)), 0);
