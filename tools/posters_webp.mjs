// Posters → WebP (SPEC §25b). Usage: node tools/posters_webp.mjs [--max 1100] [--q 82]
// Reads assets/papers/*.png (the masters, kept in git), writes assets/papers/<id>.webp, longest side ≤ --max px.
// posters.js draws them into ≤ ~1200 px canvases, so 1100 px (the figure fills < 80% of the 1400 px poster canvas) keeps them crisp at hover zoom.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const sharp = createRequire(import.meta.url)("sharp");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { max: 1100, q: 82 };
const a = process.argv.slice(2); for (let i = 0; i < a.length; i += 2) opt[a[i].replace(/^--/, "")] = Number(a[i + 1]);
const dir = path.join(root, "assets/papers");
for (const f of fs.readdirSync(dir).filter((f) => f.endsWith(".png"))) {
	const out = path.join(dir, f.replace(/\.png$/, ".webp"));
	await sharp(path.join(dir, f)).resize(opt.max, opt.max, { fit: "inside", withoutEnlargement: true }).webp({ quality: opt.q, effort: 6, smartSubsample: true }).toFile(out);
	console.log(f, fs.statSync(path.join(dir, f)).size, "→", path.basename(out), fs.statSync(out).size);
}
