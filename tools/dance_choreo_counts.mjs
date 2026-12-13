#!/usr/bin/env node
// Plan a danceData snapshot and print the headline counts (conga riders, front line, apex, finale),
// the input warnings and why rats were left out. Usage:
//   node tools/dance_choreo_counts.mjs [tools/dance_test_fixture_engine.json] [--no-resolve]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createDance, readDanceMetaFromGlb, propNodesFromGlb, recordPlayerFrom } from "../src/characters/dance.js";
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const arg = process.argv.slice(2).find((a) => !a.startsWith("--")) || path.join(root, "tools/dance_test_fixture_engine.json");
const J = (p) => JSON.parse(fs.readFileSync(path.isAbsolute(p) ? p : path.join(root, p), "utf8"));
const fx = J(arg), danceData = fx.danceData || fx;
const rp = path.join(root, "assets/models/record_player.glb");
const d = createDance({ danceData, beatMap: J("content/music/worlds_end_rhapsody.beats.json"), choreo: J("content/music/worlds_end_rhapsody.choreo.json"), meta: readDanceMetaFromGlb(fs.readFileSync(path.join(root, "assets/models/rat_dances.glb"))), recordPlayer: fs.existsSync(rp) ? recordPlayerFrom(propNodesFromGlb(fs.readFileSync(rp))) : null, seed: 7, resolve: !process.argv.includes("--no-resolve"), debug: process.argv.includes("--debug") });
export const counts = countsOf(d);
console.log(JSON.stringify(counts, null, 1));
export function countsOf(d) {
	const present = (id, b) => !(d.plan.rats[id].cancelled || []).some(([a, z]) => b >= a && b <= z);
	const ev = (re) => d.timeline.filter((e) => re.test(e.type + " " + e.label) && e.who?.length);
	const kept = (e) => e.who.filter((id) => !(d.plan.rats[id].cancelled || []).some(([a, z]) => a <= e.b1 + 4 && z >= e.b1 - 1)).length;
	const out = { rats: d.ids.length, warnings: d.inputWarnings, events: {} };
	for (const [k, re] of [["conga", /^conga /], ["peakA_front_line", /formation .*peak A|formation .*front line/i], ["apex", /formation .*apex/i], ["final_formation", /formation .*final/i]]) {
		const e = ev(re)[0];
		out.events[k] = e ? { planned: e.who.length, kept: kept(e), label: e.label } : null;
	}
	out.cancelled = Object.fromEntries(d.ids.filter((id) => d.plan.rats[id].cancelled?.length).map((id) => [id, d.plan.rats[id].cancelled.length]));
	out.left_out = d.plan.leftOut || [];
	return out;
}
