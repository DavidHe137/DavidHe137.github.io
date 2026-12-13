// Renders the props track's printed/handwritten artwork to PNGs (alpha) with Chromium canvas.
//   node tools/blender/props_text.mjs [--out assets/build/props_text]
// Consumed by props_*.py (load_png). Uses only system fonts; all artwork is original.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(path.resolve("tools/package.json"));
let chromium;
try { ({ chromium } = require("playwright")); } catch { ({ chromium } = createRequire(import.meta.url)("playwright")); }

const out = process.argv.includes("--out") ? process.argv[process.argv.indexOf("--out") + 1] : "assets/build/props_text";
fs.mkdirSync(out, { recursive: true });

// Each job: name, w, h, draw(ctx, w, h, rnd, hand) as source text evaluated in the page.
const jobs = {
	"recipe_card.png": [1024, 613, `
		hand("Tomato & Egg Noodles", 60, 92, 54, { slant: -0.04, color: "#1d2a5e" });
		hand("(Ma's way)", 640, 90, 30, { color: "#1d2a5e" });
		const lines = ["4 eggs - beat w/ a pinch of salt", "4 ripe tomatoes - X, 30s boil, ice, peel", "3 green onions: whites / greens apart", "noodles in the same pot! drain", "wok: eggs just set - out", "whites, tomatoes till saucy + pinch sugar", "eggs back in - ladle over, greens on top"];
		lines.forEach((l, i) => hand(l, 52 + (i % 2) * 6, 166 + i * 58, 36, { color: "#22306a" }));
		// underline + little doodles
		ctx.strokeStyle = "#1d2a5e"; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(60, 106); ctx.bezierCurveTo(250, 114, 420, 100, 600, 108); ctx.stroke();
		ctx.beginPath(); ctx.arc(930, 560, 22, 0, 6.28); ctx.stroke();
		ctx.beginPath(); ctx.moveTo(918, 552); ctx.lineTo(921, 555); ctx.moveTo(939, 552); ctx.lineTo(942, 555); ctx.moveTo(918, 568); ctx.quadraticCurveTo(930, 578, 942, 568); ctx.stroke();
		hand("*", 590, 340, 44, { color: "#b0302a" });
	`],
	"matchbox_label.png": [1024, 567, `
		const cx = w * 0.5;
		ctx.fillStyle = "#23426e"; ctx.fillRect(0, 0, w, h);
		ctx.fillStyle = "#efe3c6"; roundRect(22, 22, w - 44, h - 44, 14); ctx.fill();
		ctx.save(); ctx.beginPath(); ctx.roundRect(22, 22, w - 44, h - 44, 14); ctx.clip();
		ctx.translate(cx, h * 0.56);
		for (let i = 0; i < 40; i++) { ctx.rotate(Math.PI / 20); ctx.fillStyle = i % 2 ? "#ecb54e" : "#efe3c6"; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-34, -620); ctx.lineTo(34, -620); ctx.closePath(); ctx.fill(); }
		ctx.restore();
		ctx.strokeStyle = "#c2372a"; ctx.lineWidth = 8; roundRect(40, 40, w - 80, h - 80, 10); ctx.stroke();
		ctx.fillStyle = "#efe3c6"; ctx.beginPath(); ctx.ellipse(cx, h * 0.56, 230, 150, 0, 0, 6.28); ctx.fill();
		ctx.strokeStyle = "#23426e"; ctx.fillStyle = "#23426e"; ctx.lineWidth = 7;
		const cy = h * 0.62;
		ctx.fillRect(cx - 98, cy - 120, 20, 135); ctx.fillRect(cx + 78, cy - 120, 20, 135);
		ctx.beginPath(); ctx.moveTo(cx - 200, cy - 6); ctx.quadraticCurveTo(cx - 150, cy - 30, cx - 88, cy - 116); ctx.quadraticCurveTo(cx, cy + 6, cx + 88, cy - 116); ctx.quadraticCurveTo(cx + 150, cy - 30, cx + 200, cy - 6); ctx.stroke();
		ctx.fillRect(cx - 205, cy + 4, 410, 12);
		ctx.lineWidth = 2.5;
		for (let k = -8; k <= 8; k++) { const x = cx + k * 20; const t = (x - (cx - 88)) / 176; const y = Math.abs(k) <= 4 ? cy - 116 + (1 - Math.pow(2 * t - 1, 2)) * 108 : cy - 40 + Math.abs(k) * 2; ctx.beginPath(); ctx.moveTo(x, cy + 4); ctx.lineTo(x, Math.min(cy, y)); ctx.stroke(); }
		ctx.fillStyle = "#c2372a"; ctx.beginPath(); ctx.ellipse(cx, cy - 175, 17, 30, 0, 0, 6.28); ctx.fill();
		ctx.fillStyle = "#ecb54e"; ctx.beginPath(); ctx.ellipse(cx, cy - 168, 8, 16, 0, 0, 6.28); ctx.fill();
		ctx.fillStyle = "#23426e"; ctx.textAlign = "center";
		ctx.font = "bold 92px 'Bitstream Charter', 'DejaVu Serif', serif"; ctx.fillText("BROOKLYN", cx, 128);
		ctx.font = "bold 46px 'DejaVu Sans', sans-serif"; ctx.fillText("SAFETY  MATCHES", cx, h - 74);
		ctx.font = "24px 'DejaVu Sans', sans-serif"; ctx.fillText("KITCHEN SIZE \u2022 STRIKE ON BOX", cx, h - 46);
	`],
	"jar_labels.png": [1024, 512, `
		const labs = [["PASTA", 0], ["BEANS", 1], ["FLOUR", 2]];
		for (const [t, i] of labs) {
			const x0 = 20 + i * 335, y0 = 120;
			ctx.fillStyle = "#c9a774"; roundRect(x0, y0, 310, 220, 10); ctx.fill();
			ctx.strokeStyle = "rgba(90,60,30,0.35)"; ctx.lineWidth = 4; roundRect(x0 + 14, y0 + 14, 282, 192, 8); ctx.stroke();
			hand(t, x0 + 46 - (t.length - 5) * 6, y0 + 140, 88, { color: "#1c1a18", weight: 1.8 });
		}
	`],
	"crate_stencil.png": [1024, 512, `
		ctx.fillStyle = "rgba(0,0,0,0)"; ctx.fillRect(0, 0, w, h);
		ctx.fillStyle = "#2c3e66"; ctx.textAlign = "center";
		ctx.font = "bold 150px 'DejaVu Sans', sans-serif"; ctx.fillText("ORCHARD", w / 2, 210);
		ctx.font = "bold 96px 'DejaVu Sans', sans-serif"; ctx.fillText("FRESH   N.Y.", w / 2, 330);
		ctx.fillStyle = "#b8402e"; ctx.beginPath(); ctx.arc(w / 2, 420, 46, 0, 6.28); ctx.fill();
		ctx.fillStyle = "#3e6a2a"; ctx.beginPath(); ctx.ellipse(w / 2 + 18, 372, 30, 12, -0.5, 0, 6.28); ctx.fill();
		// stencil bridges: cut thin gaps through letters
		ctx.globalCompositeOperation = "destination-out";

		ctx.globalCompositeOperation = "source-over";
	`],
	"oil_label.png": [512, 640, `
		ctx.fillStyle = "#efe6cf"; ctx.fillRect(0, 0, w, h);
		ctx.strokeStyle = "#2f4a2a"; ctx.lineWidth = 6; ctx.strokeRect(18, 18, w - 36, h - 36);
		ctx.lineWidth = 2; ctx.strokeRect(30, 30, w - 60, h - 60);
		ctx.fillStyle = "#2f4a2a"; ctx.textAlign = "center";
		ctx.font = "bold 104px 'Bitstream Charter', serif"; ctx.fillText("OLIO", w / 2, 150);
		ctx.font = "italic 38px 'Caladea', serif"; ctx.fillText("extra vergine di oliva", w / 2, 205);
		// olive branch
		ctx.strokeStyle = "#4a6a32"; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(140, 420); ctx.quadraticCurveTo(256, 300, 380, 330); ctx.stroke();
		for (let i = 0; i < 7; i++) { const t = i / 6; const x = 140 + 240 * t, y = 420 - 110 * Math.sin(t * 2.4) + 10 * t; ctx.save(); ctx.translate(x, y); ctx.rotate(-0.6 + (i % 2) * 1.3); ctx.fillStyle = "#5c7a3a"; ctx.beginPath(); ctx.ellipse(0, -26, 9, 28, 0, 0, 6.28); ctx.fill(); ctx.restore(); }
		ctx.fillStyle = "#3a4a1a"; for (const [x, y] of [[230, 360], [300, 372], [265, 395]]) { ctx.beginPath(); ctx.ellipse(x, y, 16, 21, 0.3, 0, 6.28); ctx.fill(); }
		ctx.fillStyle = "#2f4a2a"; ctx.font = "30px 'DejaVu Serif', serif"; ctx.fillText("FRANTOIO DEL COLLE", w / 2, 520); ctx.font = "24px 'DejaVu Sans', sans-serif"; ctx.fillText("500 ml", w / 2, 575);
	`],
	"wine_label.png": [512, 512, `
		ctx.fillStyle = "#ece4d2"; ctx.fillRect(0, 0, w, h);
		ctx.fillStyle = "#5a1020"; ctx.textAlign = "center";
		ctx.font = "italic 92px 'Caladea', serif"; ctx.fillText("Rosso", w / 2, 170);
		ctx.font = "26px 'DejaVu Serif', serif"; ctx.fillText("DELLA CASA", w / 2, 215);
		ctx.strokeStyle = "#5a1020"; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(120, 250); ctx.lineTo(392, 250); ctx.stroke();
		ctx.beginPath(); for (let i = 0; i < 5; i++) { ctx.moveTo(180 + i * 38, 330); ctx.arc(170 + i * 38, 330, 10, 0, 6.28); } ctx.fillStyle = "#6a1a30"; ctx.fill();
		ctx.font = "22px 'DejaVu Sans', sans-serif"; ctx.fillStyle = "#5a1020"; ctx.fillText("2019  \u2022  13% vol", w / 2, 420);
	`],
	"book_spines.png": [1024, 1024, `
		const books = [["THE LITTLE KITCHEN", "#7a2a22", "#e8d8b0"], ["SALT & SMOKE", "#24405e", "#e8d8b0"], ["BROOKLYN SUPPERS", "#e2c48a", "#3a2a1a"], ["PASTA DAYS", "#3e5a36", "#f0e2c0"], ["THE BREAD BOOK", "#c8642a", "#f4ead2"], ["SOUPS", "#2a2a2a", "#d8b060"], ["VEGETABLE", "#8a9a5a", "#2a2a1a"], ["SWEET", "#b04a5a", "#f4e8d8"]];
		books.forEach(([t, bg, fg], i) => {
			const y = i * 128; ctx.fillStyle = bg; ctx.fillRect(0, y, w, 128);
			ctx.fillStyle = fg; ctx.globalAlpha = 0.9; ctx.fillRect(0, y + 10, w, 4); ctx.fillRect(0, y + 114, w, 4); ctx.globalAlpha = 1;
			ctx.font = "bold 58px 'Bitstream Charter', 'DejaVu Serif', serif"; ctx.textAlign = "left"; ctx.fillText(t, 60, y + 84);
			ctx.font = "34px 'DejaVu Sans', sans-serif"; ctx.textAlign = "right"; ctx.fillText(["Moreau", "Okafor", "Lin", "Ricci", "Hale", "Park", "Silva", "Novak"][i], w - 60, y + 80);
		});
	`],
	"photos.png": [1024, 1024, `
		// four original "snapshots" 512x512: sunset beach, mountain lake, bridge at dusk, a dog on grass (silhouette)
		const sky = (x, y, s, c1, c2) => { const g = ctx.createLinearGradient(0, y, 0, y + s); g.addColorStop(0, c1); g.addColorStop(1, c2); ctx.fillStyle = g; ctx.fillRect(x, y, s, s); };
		sky(0, 0, 512, "#f6a35a", "#f3d6a0"); ctx.fillStyle = "#ffe3a0"; ctx.beginPath(); ctx.arc(250, 250, 46, 0, 6.28); ctx.fill();
		ctx.fillStyle = "#3d6a8a"; ctx.fillRect(0, 280, 512, 120); ctx.fillStyle = "#e8cf9c"; ctx.fillRect(0, 400, 512, 112);
		ctx.fillStyle = "rgba(255,230,170,0.6)"; for (let i = 0; i < 9; i++) ctx.fillRect(200 + (i % 3) * 20, 290 + i * 12, 90 - i * 6, 3);
		sky(512, 0, 512, "#7fb0d8", "#dfeaf0"); ctx.fillStyle = "#6a7a8a"; ctx.beginPath(); ctx.moveTo(512, 300); ctx.lineTo(640, 140); ctx.lineTo(730, 230); ctx.lineTo(830, 110); ctx.lineTo(1024, 290); ctx.lineTo(1024, 320); ctx.lineTo(512, 320); ctx.fill();
		ctx.fillStyle = "#f4f6f8"; ctx.beginPath(); ctx.moveTo(810, 130); ctx.lineTo(830, 110); ctx.lineTo(852, 132); ctx.lineTo(832, 140); ctx.fill();
		ctx.fillStyle = "#2e5a3a"; ctx.fillRect(512, 300, 512, 40); ctx.fillStyle = "#4a7a9a"; ctx.fillRect(512, 340, 512, 172);
		sky(0, 512, 512, "#1c2a50", "#d07a5a"); ctx.fillStyle = "#14182a"; ctx.fillRect(0, 900, 512, 124);
		ctx.strokeStyle = "#14182a"; ctx.lineWidth = 10; ctx.fillStyle = "#14182a"; ctx.fillRect(140, 700, 22, 210); ctx.fillRect(360, 700, 22, 210);
		ctx.beginPath(); ctx.moveTo(0, 860); ctx.quadraticCurveTo(80, 820, 150, 705); ctx.quadraticCurveTo(260, 900, 370, 705); ctx.quadraticCurveTo(440, 820, 512, 860); ctx.stroke(); ctx.fillRect(0, 880, 512, 14);
		ctx.fillStyle = "#ffd890"; for (let i = 0; i < 40; i++) ctx.fillRect((i * 97) % 512, 930 + (i * 37) % 60, 4, 6);
		sky(512, 512, 512, "#a8c8e8", "#e8f0f4"); ctx.fillStyle = "#5a8a3a"; ctx.fillRect(512, 780, 512, 244);
		ctx.fillStyle = "#3a2a1e"; ctx.beginPath(); ctx.ellipse(770, 800, 110, 55, 0, 0, 6.28); ctx.fill(); ctx.beginPath(); ctx.ellipse(880, 730, 50, 45, 0, 0, 6.28); ctx.fill();
		ctx.fillRect(690, 820, 20, 90); ctx.fillRect(820, 820, 20, 90); ctx.fillRect(730, 830, 18, 80); ctx.fillRect(790, 830, 18, 80);
		ctx.beginPath(); ctx.ellipse(905, 700, 18, 32, 0.4, 0, 6.28); ctx.fill(); ctx.beginPath(); ctx.moveTo(660, 790); ctx.quadraticCurveTo(620, 740, 640, 700); ctx.lineWidth = 14; ctx.strokeStyle = "#3a2a1e"; ctx.stroke();
	`],
	"postcards.png": [1024, 512, `
		// two original postcards 512x340-ish on a 1024x512 tile
		ctx.fillStyle = "#f2e8d0"; ctx.fillRect(0, 0, w, h);
		const g = ctx.createLinearGradient(0, 0, 0, 300); g.addColorStop(0, "#5ab0d0"); g.addColorStop(1, "#f6e6b0"); ctx.fillStyle = g; ctx.fillRect(16, 16, 480, 300);
		ctx.fillStyle = "#f2c060"; ctx.fillRect(16, 250, 480, 66); ctx.fillStyle = "#d84a3a"; ctx.beginPath(); ctx.arc(330, 170, 70, Math.PI, 0); ctx.lineWidth = 10; ctx.strokeStyle = "#d84a3a"; ctx.stroke();
		for (let i = 0; i < 9; i++) { ctx.fillStyle = i % 2 ? "#d84a3a" : "#fff"; ctx.fillRect(110 + i * 14, 140, 14, 110); }
		ctx.fillStyle = "#1a3a6a"; ctx.font = "bold italic 56px 'Bitstream Charter', serif"; ctx.textAlign = "left"; ctx.fillText("Greetings from", 40, 80); ctx.font = "bold 70px 'DejaVu Sans', sans-serif"; ctx.fillStyle = "#d84a3a"; ctx.fillText("THE SHORE", 40, 300);
		const g2 = ctx.createLinearGradient(0, 0, 0, 300); g2.addColorStop(0, "#2a3a6a"); g2.addColorStop(1, "#e88a6a"); ctx.fillStyle = g2; ctx.fillRect(528, 16, 480, 300);
		ctx.fillStyle = "#1a1a2a"; const bx = [540, 580, 610, 650, 700, 730, 780, 820, 860, 900, 950, 980]; bx.forEach((x, i) => { const hh = 80 + ((i * 53) % 140); ctx.fillRect(x, 316 - hh, 34, hh); });
		ctx.fillStyle = "#ffd890"; for (let i = 0; i < 120; i++) ctx.fillRect(540 + (i * 71) % 460, 200 + (i * 29) % 110, 3, 4);
		ctx.fillStyle = "#fff"; ctx.font = "bold 44px 'DejaVu Sans', sans-serif"; ctx.textAlign = "center"; ctx.fillText("NEW YORK", 768, 80);
		ctx.fillStyle = "#f2e8d0"; ctx.fillRect(0, 330, w, h - 330);
	`],
};

const page_src = `<!doctype html><canvas id=c></canvas><script>
function mulberry(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
window.render = (w, h, body, seed) => {
	const c = document.getElementById("c"); c.width = w; c.height = h;
	const ctx = c.getContext("2d"); ctx.clearRect(0, 0, w, h);
	const rnd = mulberry(seed);
	const roundRect = (x, y, ww, hh, r) => { ctx.beginPath(); ctx.roundRect(x, y, ww, hh, r); };
	// pseudo-handwriting: italic serif glyphs, each jittered in size, rotation and baseline, drawn twice for ink pooling
	const hand = (text, x, y, size, o = {}) => {
		const col = o.color || "#1d2a5e"; const slant = o.slant || 0;
		let cx = x;
		for (const ch of text) {
			const s = size * (0.92 + rnd() * 0.16);
			ctx.save();
			ctx.translate(cx, y + Math.sin(cx * 0.013) * size * 0.06 + (rnd() - 0.5) * size * 0.05);
			ctx.rotate((rnd() - 0.5) * 0.09 + slant);
			ctx.transform(1, 0, -0.18, 1, 0, 0);
			ctx.font = "italic " + (o.weight ? "bold " : "") + s.toFixed(1) + "px 'Caladea', 'Bitstream Charter', 'FreeSerif', serif";
			ctx.fillStyle = col; ctx.globalAlpha = 0.82 + rnd() * 0.18;
			ctx.fillText(ch, 0, 0);
			ctx.globalAlpha = 0.25; ctx.fillText(ch, 0.6, 0.4);
			ctx.restore();
			ctx.font = "italic " + s.toFixed(1) + "px 'Caladea', 'Bitstream Charter', serif";
			cx += ctx.measureText(ch).width * (0.93 + rnd() * 0.05);
		}
	};
	new Function("ctx", "w", "h", "rnd", "hand", "roundRect", body)(ctx, w, h, rnd, hand, roundRect);
	return c.toDataURL("image/png");
};
</script>`;

const browser = await chromium.launch();
const page = await browser.newPage();
await page.setContent(page_src);
let seed = 7;
for (const [name, [w, h, body]] of Object.entries(jobs)) {
	const url = await page.evaluate(([w, h, b, s]) => window.render(w, h, b, s), [w, h, body, seed++]);
	fs.writeFileSync(path.join(out, name), Buffer.from(url.split(",")[1], "base64"));
	console.log("wrote", name);
}
await browser.close();
