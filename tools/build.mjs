// Production bundle for /kitchen.html: node tools/build.mjs [--check]
// One minified ES module (dist/kitchen.js; and dist/dance.js, for the record player) with three.js and every src/ module the lean path
// loads, so the page makes one script request instead of a ~20-hop module waterfall across two origins.
//   * tryImport("/src/x.js") calls get a static import() thunk (bundled inline, no HEAD probe).
//   * import.meta.url in each src file becomes that file's served URL, so relative asset URLs keep working.
//   * __BUILD_FILES__: the list of served asset/content files, so head() answers without a HEAD request.
// kitchen.html loads dist/kitchen.js on the live site and src/main.js on localhost / ?dev=1 / ?render=full.
// --check exits 1 if dist/kitchen.js is stale (src/ or content file list changed since the last build).
import * as esbuild from "esbuild";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execSync } from "node:child_process";
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const nm = path.join(root, "tools/node_modules");
const out = path.join(root, "dist/kitchen.js");

const files = execSync("git ls-files assets content src", { cwd: root }).toString().trim().split("\n").filter(Boolean).map((f) => "/" + f).sort();
const srcFiles = files.filter((f) => f.startsWith("/src/"));
const hash = crypto.createHash("sha256");
for (const f of srcFiles) hash.update(f).update(fs.readFileSync(path.join(root, f)));
hash.update(JSON.stringify(files));
hash.update(fs.readFileSync(new URL(import.meta.url)));
const stamp = hash.digest("hex").slice(0, 16);

if (process.argv.includes("--check")) {
	const cur = fs.existsSync(out) ? (fs.readFileSync(out, "utf8").match(/kitchen-build ([0-9a-f]{16})/) || [])[1] : null;
	if (cur !== stamp) { console.error(`dist/kitchen.js is stale (built ${cur}, sources ${stamp}): run node tools/build.mjs`); process.exit(1); }
	const clips = (await import("./bake_clips.mjs")).staleClips(); if (clips) { console.error(`${clips}: run node tools/bake_clips.mjs`); process.exit(1); }
	console.log("dist/kitchen.js up to date", stamp);
	process.exit(0);
}

// Full-render-only code (?render=full, the PBR/post-stack path). kitchen.html sends ?render=full to src/main.js,
// so the bundle (always lean) swaps these for stubs that fail loudly if anything ever reaches them.
const STUBS = {
	"loaders/KTX2Loader.js": ["KTX2Loader"],
	"loaders/EXRLoader.js": ["EXRLoader"],
	"postprocessing/GTAOPass.js": ["GTAOPass"],
	"lights/RectAreaLightUniformsLib.js": ["RectAreaLightUniformsLib"],
};
const FULL_ONLY = new Set(["/src/world/skyline.js"]); // left as a runtime import (never reached in lean)
// What only the record player needs, in a file of its own that is fetched after the start (dance_bridge.js, load())
const LATER = { "/src/characters/dance.js": "dance", "/src/world/music.js": "music" };
const stubCode = (names) => names.map((n) => `export class ${n} { constructor() { this.n = ${JSON.stringify(n)}; } setTranscoderPath() { return this; } detectSupport() { return this; } setDataType() { return this; } loadAsync() { return Promise.reject(new Error("${n}: full render path only (bundle is lean)")); } load(u, a, b, e) { e?.(new Error("${n}: full render path only")); } static init() { throw new Error("${n}: full render path only"); } }`).join("\n");

const plugin = {
	name: "kitchen",
	setup(b) {
		b.onResolve({ filter: /^three$/ }, () => ({ path: path.join(nm, "three/build/three.module.js") }));
		b.onResolve({ filter: /^three\/addons\// }, (a) => {
			const sub = a.path.slice("three/addons/".length);
			if (STUBS[sub]) return { path: sub, namespace: "stub" };
			return { path: path.join(nm, "three/examples/jsm", sub) };
		});
		b.onLoad({ filter: /.*/, namespace: "stub" }, (a) => ({ contents: stubCode(STUBS[a.path]), loader: "js" }));
		b.onResolve({ filter: /^\/dist\/dance\.js$/ }, () => ({ external: true }));
		b.onResolve({ filter: /^three-mesh-bvh$/ }, () => ({ external: true })); // (full path only)
		b.onLoad({ filter: /\/src\/.*\.js$/ }, (a) => {
			const rel = "/" + path.relative(root, a.path).split(path.sep).join("/");
			let s = fs.readFileSync(a.path, "utf8");
			s = s.replace(/tryImport\("(\/src\/[^"]+\.js)"\)/g, (all, u) => {
				if (FULL_ONLY.has(u)) return all;
				if (LATER[u]) return `tryImport(${JSON.stringify(u)}, () => import("/dist/dance.js").then((m) => m.${LATER[u]}))`;
				const target = path.relative(path.dirname(a.path), path.join(root, u)).split(path.sep).join("/");
				return `tryImport(${JSON.stringify(u)}, () => import(${JSON.stringify(target.startsWith(".") ? target : "./" + target)}))`;
			});
			s = s.replace(/new URLSearchParams\(location\.search\)\.get\("render"\) !== "full"/g, "true"); // the bundle is always lean: what only the full path uses falls away
			s = s.replace(/import\.meta\.url/g, `(location.origin + ${JSON.stringify(rel)})`);
			return { contents: s, loader: "js" };
		});
	},
};

const options = {
	bundle: true, format: "esm", minify: true, target: "es2022", outfile: out, write: false, metafile: true,
	legalComments: "none", plugins: [plugin],
	define: { __BUILD_FILES__: JSON.stringify(files) },
	banner: { js: `/* kitchen-build ${stamp} — generated by tools/build.mjs from src/; do not edit */` },
	logLevel: "warning",
};
const r = await esbuild.build({ entryPoints: [path.join(root, "src/main.js")], ...options });
const later = await esbuild.build({ stdin: { contents: Object.entries(LATER).map(([u, n]) => `export * as ${n} from ".${u}";`).join("\n"), resolveDir: root }, ...options });
fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, r.outputFiles[0].contents);
fs.writeFileSync(path.join(root, "dist/dance.js"), later.outputFiles[0].contents);
const inputs = Object.entries(r.metafile.outputs[Object.keys(r.metafile.outputs)[0]].inputs).sort((a, b) => b[1].bytesInOutput - a[1].bytesInOutput);
const gz = (await import("node:zlib")).gzipSync(r.outputFiles[0].contents).length;
console.log(`dist/kitchen.js ${(r.outputFiles[0].contents.length / 1024).toFixed(0)} KB (${(gz / 1024).toFixed(0)} KB gzip), ${inputs.length} modules, build ${stamp}`);
for (const [f, v] of inputs.slice(0, 12)) console.log(`  ${(v.bytesInOutput / 1024).toFixed(0).padStart(5)} KB  ${path.relative(root, f)}`);
